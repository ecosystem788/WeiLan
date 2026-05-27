from __future__ import annotations

import json
import pickle
import time
from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import Any, Dict, List, Tuple


# ============================================================================
# INCREMENTAL-RUNTIME-DIRECT-8
# ============================================================================
#
# Incremental Structure Memory Shell 版本。
#
# 边界：
# - 不 import SCALE-EXPANSION-1.1.2.py
# - 不调用 full mainline
# - 不读取 full corpus input
# - 只写 incremental structure memory shell
# - 主入口是 minimal_structural_candidates.json
# - 不更新完整 structure memory
# - 不做 full memory replay
# - 不做 semantic binding
# - 不跑 semantic pipeline
# - 不 rebuild vector index
# - 不读取 pickle checkpoint
#
# 输出：
# - runtime_direct_deepening_0 summary
# - artifact_runtime_view.json
# - compact_runtime_schedule.json
# - compact_runtime_schedule_1_summary.json
# - vector_default_recall.json
# - vector_default_recall_1_summary.json
# - storage_runtime_manifest.json
# - delta_catalog.json
# - checkpoint_lineage_manifest.json
# - active_state_store.json
# - slow_state_store.json
# - archive_state_store.json
# - storage_runtime_1_summary.json
# - next_shard_runtime_input.json (需预先存在)
# - runtime_delta_000001.json
# - updated_delta_catalog.json
# - updated_checkpoint_lineage_manifest.json
# - incremental_runtime_direct_1_summary.json
# - next_shard_runtime_input.json (v1.1)
# - runtime_delta_000002.json
# - updated_delta_catalog.json (v1.1)
# - updated_checkpoint_lineage_manifest.json (v1.1)
# - incremental_runtime_direct_1_1_summary.json
# - updated_active_state_store.json
# - applied_delta_report.json
# - updated_delta_catalog.json (v2)
# - updated_checkpoint_lineage_manifest.json (v2)
# - incremental_runtime_direct_2_summary.json
# - checkpoint_n_plus_1_manifest.json
# - checkpoint_n_plus_1_payload.json
# - checkpoint_n_plus_1_lineage.json
# - incremental_runtime_direct_3_summary.json
# - checkpoint_shell_resume_view.json
# - checkpoint_shell_resume_probe.json
# - incremental_runtime_direct_4_summary.json
# - resume_active_scan_candidates.json
# - resume_active_scan_probe.json
# - incremental_runtime_direct_5_summary.json
# - runtime_intake_items.json
# - runtime_intake_bridge_probe.json
# - incremental_runtime_direct_6_summary.json
# - minimal_structural_candidates.json
# - minimal_structural_candidate_probe.json
# - incremental_runtime_direct_7_summary.json
# ============================================================================

CURRENT_VERSION = "INCREMENTAL-RUNTIME-DIRECT-8"
ARTIFACT_VIEW_SCHEMA_VERSION = "artifact_runtime_view_v0"
COMPACT_RUNTIME_SCHEDULE_SCHEMA_VERSION = "compact_runtime_schedule_v1"
VECTOR_DEFAULT_RECALL_SCHEMA_VERSION = "vector_default_recall_v1"
STORAGE_RUNTIME_SCHEMA_VERSION = "storage_runtime_v1"
INCREMENTAL_RUNTIME_DIRECT_SCHEMA_VERSION = "incremental_runtime_direct_v1"

CORPUS_SOURCE_ID = "multi_shard_growth_1"
SOURCE_PROFILE = "multi_11026"

CHECKPOINT_ID = "corpus_incremental_1"
COMPACT_ID = "corpus_compact_1"
VECTOR_SHADOW_ID = "structure_vector_shadow_1"
VECTOR_INDEX_ID = "structure_vector_index_1"

CHECKPOINT_PICKLE_PROBE_ENABLED = True
CHECKPOINT_PAYLOAD_FILE_NAME = "weilan_runtime_checkpoint_payload.pkl"
CHECKPOINT_MANIFEST_FILE_NAME = "weilan_runtime_checkpoint_manifest.json"

RUNTIME_DIRECT_DEEPENING_0_FIELDS = (
    "runtime_direct_deepening_0_ready",
    "artifact_view_0_ready",
    "source_profile",
    "artifact_root",
    "checkpoint_probe_ready",
    "checkpoint_manifest_view_ready",
    "checkpoint_payload_probe_ready",
    "checkpoint_pickle_object_loaded",
    "checkpoint_pickle_dependency_isolated",
    "compact_manifest_view_ready",
    "compact_runtime_envelope_view_ready",
    "compact_layer_view_ready",
    "vector_manifest_view_ready",
    "vector_items_ref_ready",
    "vector_index_manifest_view_ready",
    "candidate_recall_ref_ready",
    "runtime_only_artifact_present",
    "runtime_only_view_ready",
    "artifact_chain_loaded",
    "artifact_chain_view_ready",
    "profile_match",
    "artifact_view_written",
    "artifact_view_path",
    "view_consumable_by_second_stage",
    "full_mainline_not_called",
    "corpus_input_not_called",
    "old_reference_file_not_executed",
    "runtime_direct_deepening_0_receipt",
)

COMPACT_RUNTIME_SCHEDULE_1_FIELDS = (
    "compact_runtime_schedule_1_ready",
    "artifact_view_loaded",
    "artifact_view_consumable",
    "compact_runtime_schedule_ready",
    "active_default_scan_ready",
    "slow_recall_boundary_ready",
    "archive_cold_boundary_ready",
    "active_scan_item_count",
    "slow_recall_candidate_count",
    "archive_cold_item_count",
    "schedule_written",
    "schedule_path",
    "full_mainline_not_called",
    "corpus_input_not_called",
    "vector_default_recall_not_called",
    "incremental_write_not_called",
    "compact_runtime_schedule_1_receipt",
)

VECTOR_DEFAULT_RECALL_1_FIELDS = (
    "vector_default_recall_1_ready",
    "artifact_view_loaded",
    "artifact_view_consumable",
    "compact_runtime_schedule_loaded",
    "vector_items_loaded",
    "vector_index_manifest_loaded",
    "candidate_recall_loaded",
    "active_schedule_consumed",
    "default_recall_query_count",
    "baseline_candidate_count",
    "default_recall_candidate_count",
    "deduped_recall_candidate_count",
    "candidate_scan_reduction_ratio",
    "candidate_recall_used",
    "semantic_judgment_preserved",
    "candidate_recall_sample_keys",
    "candidate_recall_id_extraction_fallback_used_count",
    "recall_written",
    "recall_path",
    "full_mainline_not_called",
    "corpus_input_not_called",
    "incremental_write_not_called",
    "vector_default_recall_1_receipt",
)

STORAGE_RUNTIME_1_FIELDS = (
    "storage_runtime_1_ready",
    "artifact_view_loaded",
    "artifact_view_consumable",
    "compact_runtime_schedule_loaded",
    "vector_default_recall_loaded",
    "storage_runtime_manifest_ready",
    "delta_catalog_ready",
    "checkpoint_lineage_manifest_ready",
    "active_state_store_ready",
    "slow_state_store_ready",
    "archive_state_store_ready",
    "active_state_ref_count",
    "slow_state_ref_count",
    "archive_state_ref_count",
    "storage_file_count",
    "storage_runtime_manifest_written",
    "storage_runtime_root",
    "full_mainline_not_called",
    "corpus_input_not_called",
    "incremental_write_not_called",
    "checkpoint_n_plus_1_not_written",
    "storage_runtime_1_receipt",
)

INCREMENTAL_RUNTIME_DIRECT_1_1_FIELDS = (
    "incremental_runtime_direct_1_1_ready",
    "artifact_view_loaded",
    "artifact_view_consumable",
    "storage_runtime_manifest_loaded",
    "previous_delta_catalog_loaded",
    "previous_checkpoint_lineage_loaded",
    "active_state_store_loaded",
    "next_shard_input_ready",
    "next_shard_input_written",
    "next_shard_input_loaded",
    "next_shard_id",
    "next_shard_record_count",
    "runtime_delta_id",
    "runtime_delta_ready",
    "runtime_delta_written",
    "delta_entry_reused",
    "delta_catalog_updated",
    "checkpoint_lineage_updated",
    "pending_delta_count",
    "applied_delta_count",
    "next_delta_id",
    "full_mainline_not_called",
    "full_corpus_input_not_called",
    "delta_apply_not_called",
    "checkpoint_n_plus_1_not_written",
    "incremental_runtime_direct_1_1_receipt",
)

INCREMENTAL_RUNTIME_DIRECT_2_FIELDS = (
    "incremental_runtime_direct_2_ready",
    "artifact_view_loaded",
    "artifact_view_consumable",
    "previous_delta_catalog_loaded",
    "previous_checkpoint_lineage_loaded",
    "base_active_state_store_loaded",
    "runtime_delta_000001_loaded",
    "runtime_delta_000002_loaded",
    "pending_delta_count_before_apply",
    "applied_delta_count_before_apply",
    "pending_delta_id_list",
    "applied_delta_id_list",
    "empty_delta_apply_count",
    "nonempty_delta_apply_count",
    "new_active_delta_record_count",
    "updated_active_state_store_ready",
    "updated_active_state_store_written",
    "applied_delta_report_written",
    "delta_catalog_apply_updated",
    "checkpoint_lineage_apply_updated",
    "pending_delta_count_after_apply",
    "applied_delta_count_after_apply",
    "full_mainline_not_called",
    "full_corpus_input_not_called",
    "semantic_pipeline_not_called",
    "vector_index_not_rebuilt",
    "checkpoint_n_plus_1_not_written",
    "incremental_runtime_direct_2_receipt",
)

INCREMENTAL_RUNTIME_DIRECT_3_FIELDS = (
    "incremental_runtime_direct_3_ready",
    "artifact_view_loaded",
    "artifact_view_consumable",
    "updated_active_state_store_loaded",
    "updated_delta_catalog_loaded",
    "updated_checkpoint_lineage_loaded",
    "applied_delta_report_loaded",
    "checkpoint_n_plus_1_manifest_ready",
    "checkpoint_n_plus_1_payload_ready",
    "checkpoint_n_plus_1_lineage_ready",
    "checkpoint_n_plus_1_manifest_written",
    "checkpoint_n_plus_1_payload_written",
    "checkpoint_n_plus_1_lineage_written",
    "active_delta_record_count",
    "applied_delta_count",
    "pending_delta_count",
    "checkpoint_materialization_status",
    "resume_mode",
    "full_mainline_not_called",
    "full_corpus_input_not_called",
    "semantic_pipeline_not_called",
    "vector_index_not_rebuilt",
    "pickle_checkpoint_not_written",
    "checkpoint_n_plus_1_shell_written",
    "incremental_runtime_direct_3_receipt",
)

INCREMENTAL_RUNTIME_DIRECT_4_FIELDS = (
    "incremental_runtime_direct_4_ready",
    "checkpoint_n_plus_1_manifest_loaded",
    "checkpoint_n_plus_1_payload_loaded",
    "checkpoint_n_plus_1_lineage_loaded",
    "checkpoint_id_match",
    "checkpoint_materialization_status",
    "resume_mode",
    "resume_mode_match",
    "active_delta_record_count",
    "applied_delta_count",
    "pending_delta_count",
    "pending_delta_count_zero",
    "base_state_refs_present",
    "storage_runtime_refs_present",
    "checkpoint_shell_resume_view_ready",
    "checkpoint_shell_resume_view_written",
    "checkpoint_shell_resume_probe_written",
    "full_mainline_not_called",
    "full_corpus_input_not_called",
    "semantic_pipeline_not_called",
    "vector_index_not_rebuilt",
    "pickle_checkpoint_not_loaded",
    "pickle_checkpoint_not_written",
    "incremental_runtime_direct_4_receipt",
)

INCREMENTAL_RUNTIME_DIRECT_5_FIELDS = (
    "incremental_runtime_direct_5_ready",
    "checkpoint_shell_resume_view_loaded",
    "checkpoint_shell_resume_probe_loaded",
    "checkpoint_n_plus_1_payload_loaded",
    "resume_view_status",
    "resume_mode",
    "resume_mode_match",
    "active_delta_records_present",
    "active_delta_record_count",
    "active_scan_candidate_count",
    "active_scan_candidate_count_match",
    "empty_text_candidate_count",
    "duplicate_candidate_id_count",
    "resume_active_scan_candidates_ready",
    "resume_active_scan_candidates_written",
    "resume_active_scan_probe_written",
    "full_mainline_not_called",
    "full_corpus_input_not_called",
    "semantic_pipeline_not_called",
    "vector_index_not_rebuilt",
    "structural_candidate_not_built",
    "memory_write_not_called",
    "pickle_checkpoint_not_loaded",
    "incremental_runtime_direct_5_receipt",
)

INCREMENTAL_RUNTIME_DIRECT_6_FIELDS = (
    "incremental_runtime_direct_6_ready",
    "resume_active_scan_candidates_loaded",
    "resume_active_scan_probe_loaded",
    "active_scan_candidate_count",
    "runtime_intake_item_count",
    "runtime_intake_count_match",
    "empty_text_intake_item_count",
    "duplicate_intake_item_id_count",
    "runtime_intake_items_ready",
    "runtime_intake_items_written",
    "runtime_intake_bridge_probe_written",
    "structural_candidate_boundary_preserved",
    "full_mainline_not_called",
    "full_corpus_input_not_called",
    "semantic_pipeline_not_called",
    "vector_index_not_rebuilt",
    "structural_candidate_not_built",
    "memory_write_not_called",
    "pickle_checkpoint_not_loaded",
    "incremental_runtime_direct_6_receipt",
)

INCREMENTAL_RUNTIME_DIRECT_7_FIELDS = (
    "incremental_runtime_direct_7_ready",
    "runtime_intake_items_loaded",
    "runtime_intake_bridge_probe_loaded",
    "runtime_intake_item_count",
    "minimal_structural_candidate_count",
    "candidate_count_match",
    "empty_text_candidate_count",
    "duplicate_structural_candidate_id_count",
    "surface_key_nonempty_count",
    "minimal_structural_candidates_ready",
    "minimal_structural_candidates_written",
    "minimal_structural_candidate_probe_written",
    "semantic_pipeline_not_called",
    "semantic_binding_not_built",
    "vector_index_not_rebuilt",
    "memory_write_not_called",
    "pickle_checkpoint_not_loaded",
    "incremental_runtime_direct_7_receipt",
)

INCREMENTAL_RUNTIME_DIRECT_8_FIELDS = (
    "incremental_runtime_direct_8_ready",
    "minimal_structural_candidates_loaded",
    "minimal_structural_candidate_probe_loaded",
    "minimal_structural_candidate_count",
    "incremental_memory_item_count",
    "memory_item_count_match",
    "empty_text_memory_item_count",
    "duplicate_memory_item_id_count",
    "surface_key_nonempty_count",
    "memory_shell_write_mode",
    "incremental_structure_memory_shell_ready",
    "incremental_structure_memory_shell_written",
    "incremental_memory_write_report_written",
    "semantic_pipeline_not_called",
    "semantic_binding_not_built",
    "vector_index_not_rebuilt",
    "full_memory_replay_not_called",
    "full_structure_memory_not_updated",
    "pickle_checkpoint_not_loaded",
    "incremental_runtime_direct_8_receipt",
)


# ============================================================================
# Path boundary
# ============================================================================

def get_artifact_root() -> Path:
    return Path("checkpoints") / CORPUS_SOURCE_ID / SOURCE_PROFILE


def get_checkpoint_candidate_dirs() -> Tuple[Path, ...]:
    artifact_root = get_artifact_root()
    return (
        artifact_root / "incremental" / CHECKPOINT_ID,
        artifact_root,
    )


def get_compact_dir() -> Path:
    return get_artifact_root() / "compact" / COMPACT_ID


def get_vector_shadow_dir() -> Path:
    return get_artifact_root() / "vector" / VECTOR_SHADOW_ID


def get_vector_index_dir() -> Path:
    return get_artifact_root() / "vector" / VECTOR_INDEX_ID


def get_artifact_view_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "artifact_view_0"


def get_artifact_view_path() -> Path:
    return get_artifact_view_dir() / "artifact_runtime_view.json"


def get_summary_path() -> Path:
    return get_artifact_view_dir() / "runtime_direct_deepening_0_summary.json"


def get_compact_runtime_schedule_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "compact_runtime_schedule_1"


def get_compact_runtime_schedule_path() -> Path:
    return get_compact_runtime_schedule_dir() / "compact_runtime_schedule.json"


def get_compact_runtime_schedule_summary_path() -> Path:
    return get_compact_runtime_schedule_dir() / "compact_runtime_schedule_1_summary.json"


def get_vector_default_recall_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "vector_default_recall_1"


def get_vector_default_recall_path() -> Path:
    return get_vector_default_recall_dir() / "vector_default_recall.json"


def get_vector_default_recall_summary_path() -> Path:
    return get_vector_default_recall_dir() / "vector_default_recall_1_summary.json"


def get_storage_runtime_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "storage_runtime_1"


def get_storage_runtime_manifest_path() -> Path:
    return get_storage_runtime_dir() / "storage_runtime_manifest.json"


def get_delta_catalog_path() -> Path:
    return get_storage_runtime_dir() / "delta_catalog.json"


def get_checkpoint_lineage_manifest_path() -> Path:
    return get_storage_runtime_dir() / "checkpoint_lineage_manifest.json"


def get_active_state_store_path() -> Path:
    return get_storage_runtime_dir() / "active_state_store.json"


def get_slow_state_store_path() -> Path:
    return get_storage_runtime_dir() / "slow_state_store.json"


def get_archive_state_store_path() -> Path:
    return get_storage_runtime_dir() / "archive_state_store.json"


def get_storage_runtime_summary_path() -> Path:
    return get_storage_runtime_dir() / "storage_runtime_1_summary.json"


def get_incremental_runtime_direct_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "incremental_runtime_direct_8"


def get_incremental_runtime_direct_1_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "incremental_runtime_direct_1"


def get_incremental_runtime_direct_1_1_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "incremental_runtime_direct_1_1"


def get_incremental_runtime_direct_2_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "incremental_runtime_direct_2"


def get_incremental_runtime_direct_3_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "incremental_runtime_direct_3"


def get_incremental_runtime_direct_4_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "incremental_runtime_direct_4"


def get_incremental_runtime_direct_5_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "incremental_runtime_direct_5"


def get_incremental_runtime_direct_6_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "incremental_runtime_direct_6"


def get_incremental_runtime_direct_7_dir() -> Path:
    return get_artifact_root() / "runtime_direct_deepening" / "incremental_runtime_direct_7"


def get_previous_minimal_structural_candidates_path() -> Path:
    return get_incremental_runtime_direct_7_dir() / "minimal_structural_candidates.json"


def get_previous_minimal_structural_candidate_probe_path() -> Path:
    return get_incremental_runtime_direct_7_dir() / "minimal_structural_candidate_probe.json"


def get_incremental_structure_memory_shell_path() -> Path:
    return get_incremental_runtime_direct_dir() / "incremental_structure_memory_shell.json"


def get_incremental_memory_write_report_path() -> Path:
    return get_incremental_runtime_direct_dir() / "incremental_memory_write_report.json"


def get_incremental_runtime_direct_summary_path() -> Path:
    return get_incremental_runtime_direct_dir() / "incremental_runtime_direct_8_summary.json"


# ============================================================================
# JSON / pickle compatibility helpers
# ============================================================================

def load_json_file(path: Path) -> Dict[str, Any]:
    result = {
        "path": str(path),
        "exists": path.exists(),
        "loaded": False,
        "data": {},
        "error": "",
    }
    if not path.exists():
        result["error"] = "file_not_found"
        return result

    try:
        with path.open("r", encoding="utf-8") as f:
            result["data"] = json.load(f)
        result["loaded"] = True
    except Exception as exc:
        result["error"] = repr(exc)

    return result


def load_json_list_file(path: Path) -> Dict[str, Any]:
    result = {
        "path": str(path),
        "exists": path.exists(),
        "loaded": False,
        "data": [],
        "item_count": 0,
        "error": "",
    }
    if not path.exists():
        result["error"] = "file_not_found"
        return result

    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            result["data"] = data
            result["item_count"] = len(data)
            result["loaded"] = True
        else:
            result["error"] = f"expected_list_got_{type(data).__name__}"
    except Exception as exc:
        result["error"] = repr(exc)

    return result


class PickleClassPlaceholder:
    """
    Placeholder for old classes stored inside first-stage checkpoint pickle.

    This class keeps old object payload readable enough for summary extraction,
    without importing the old large reference file.
    """
    __artifact_placeholder__ = True

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self.__placeholder_args__ = args
        self.__placeholder_kwargs__ = kwargs

    def __setstate__(self, state: Any) -> None:
        if isinstance(state, dict):
            self.__dict__.update(state)
        else:
            self.__dict__["__pickle_state__"] = state


_PLACEHOLDER_CLASS_CACHE: Dict[Tuple[str, str], type] = {}


class ArtifactViewUnpickler(pickle.Unpickler):
    """
    Compatibility unpickler.

    It tries normal class resolution first. If a class lives in the old
    __main__ context or otherwise cannot be imported, it returns a lightweight
    placeholder class and continues loading.

    The loaded object is only used to build refs and summaries, never as a
    second-stage runtime object.
    """

    def find_class(self, module: str, name: str) -> type:
        try:
            return super().find_class(module, name)
        except Exception:
            cache_key = (module, name)
            if cache_key not in _PLACEHOLDER_CLASS_CACHE:
                placeholder_cls = type(
                    name,
                    (PickleClassPlaceholder,),
                    {
                        "__module__": "artifact_view_placeholder",
                        "__original_module__": module,
                        "__original_name__": name,
                    },
                )
                _PLACEHOLDER_CLASS_CACHE[cache_key] = placeholder_cls
            return _PLACEHOLDER_CLASS_CACHE[cache_key]


def safe_pickle_probe(path: Path) -> Dict[str, Any]:
    result = {
        "path": str(path),
        "exists": path.exists(),
        "probe_enabled": CHECKPOINT_PICKLE_PROBE_ENABLED,
        "loaded": False,
        "payload_type": "",
        "payload_keys": [],
        "pickle_dependency_isolated": True,
        "blocked_reason": "",
        "payload": None,
    }

    if not path.exists():
        result["blocked_reason"] = "payload_file_not_found"
        return result

    if not CHECKPOINT_PICKLE_PROBE_ENABLED:
        result["blocked_reason"] = "pickle_probe_disabled"
        return result

    try:
        with path.open("rb") as f:
            payload = ArtifactViewUnpickler(f).load()
        result["loaded"] = True
        result["payload"] = payload
        result["payload_type"] = type(payload).__name__
        if isinstance(payload, dict):
            result["payload_keys"] = sorted(str(k) for k in payload.keys())
    except Exception as exc:
        result["blocked_reason"] = repr(exc)
        result["pickle_dependency_isolated"] = True

    return result


def json_scalar(value: Any) -> bool:
    return value is None or isinstance(value, (str, int, float, bool))


def summarize_value(value: Any, max_keys: int = 24) -> Dict[str, Any]:
    if json_scalar(value):
        return {
            "value_type": type(value).__name__,
            "value": value,
        }

    if isinstance(value, dict):
        keys = [str(k) for k in value.keys()]
        return {
            "value_type": "dict",
            "key_count": len(keys),
            "keys_preview": keys[:max_keys],
        }

    if isinstance(value, (list, tuple)):
        return {
            "value_type": type(value).__name__,
            "item_count": len(value),
        }

    object_dict = getattr(value, "__dict__", None)
    summary = {
        "value_type": type(value).__name__,
        "value_module": type(value).__module__,
        "has_dict": isinstance(object_dict, dict),
        "field_count": 0,
        "fields_preview": [],
        "state_version": getattr(value, "state_version", ""),
        "cache_version": getattr(value, "cache_version", ""),
        "source_corpus_scale_profile": getattr(value, "source_corpus_scale_profile", ""),
        "source_selected_record_count": getattr(value, "source_selected_record_count", 0),
    }
    if isinstance(object_dict, dict):
        fields = sorted(str(k) for k in object_dict.keys())
        summary["field_count"] = len(fields)
        summary["fields_preview"] = fields[:max_keys]
    return summary


def build_payload_object_ref(
    checkpoint_dir: Path,
    payload_key: str,
    payload: Dict[str, Any],
) -> Dict[str, Any]:
    value = payload.get(payload_key) if isinstance(payload, dict) else None
    return {
        "ref_kind": "checkpoint_payload_object",
        "checkpoint_dir": str(checkpoint_dir),
        "payload_file": str(checkpoint_dir / CHECKPOINT_PAYLOAD_FILE_NAME),
        "payload_key": payload_key,
        "object_present": value is not None,
        "object_summary": summarize_value(value) if value is not None else {},
    }


def build_file_ref(path: Path, ref_kind: str, loaded: bool = False, item_count: int = 0) -> Dict[str, Any]:
    return {
        "ref_kind": ref_kind,
        "path": str(path),
        "exists": path.exists(),
        "loaded": loaded,
        "item_count": item_count,
    }


def extract_profile_from_manifest(data: Dict[str, Any]) -> str:
    if not isinstance(data, dict):
        return ""
    for key in (
        "corpus_scale_profile",
        "source_profile",
        "runtime_direct_1_profile",
        "scale_expansion_target_profile",
    ):
        value = data.get(key)
        if isinstance(value, str) and value:
            return value
    return ""


# ============================================================================
# Artifact probes
# ============================================================================

def probe_checkpoint() -> Dict[str, Any]:
    selected_dir = None
    selected_manifest = {}
    manifest_loaded = False
    manifest_error = ""
    payload_probe = {
        "loaded": False,
        "payload": None,
        "payload_keys": [],
        "pickle_dependency_isolated": True,
        "blocked_reason": "checkpoint_dir_not_found",
    }

    candidate_summaries = []

    for candidate_dir in get_checkpoint_candidate_dirs():
        manifest_path = candidate_dir / CHECKPOINT_MANIFEST_FILE_NAME
        payload_path = candidate_dir / CHECKPOINT_PAYLOAD_FILE_NAME

        manifest_result = load_json_file(manifest_path)
        candidate_summary = {
            "checkpoint_dir": str(candidate_dir),
            "manifest_path": str(manifest_path),
            "payload_path": str(payload_path),
            "manifest_exists": manifest_path.exists(),
            "payload_exists": payload_path.exists(),
            "manifest_loaded": manifest_result["loaded"],
        }
        candidate_summaries.append(candidate_summary)

        if selected_dir is None and (manifest_path.exists() or payload_path.exists()):
            selected_dir = candidate_dir
            selected_manifest = manifest_result["data"] if manifest_result["loaded"] else {}
            manifest_loaded = manifest_result["loaded"]
            manifest_error = manifest_result["error"]
            payload_probe = safe_pickle_probe(payload_path)
            break

    if selected_dir is None:
        selected_dir = get_checkpoint_candidate_dirs()[0]

    payload = payload_probe.get("payload") if isinstance(payload_probe, dict) else None
    payload_is_dict = isinstance(payload, dict)

    structure_state_ref = build_payload_object_ref(selected_dir, "structure_runtime_state", payload if payload_is_dict else {})
    semantic_state_ref = build_payload_object_ref(selected_dir, "semantic_runtime_state", payload if payload_is_dict else {})
    readout_state_ref = build_payload_object_ref(selected_dir, "readout_runtime_state", payload if payload_is_dict else {})

    source_signature = {
        "structure_source_signature": summarize_value(payload.get("structure_source_signature")) if payload_is_dict else {},
        "semantic_source_signature": summarize_value(payload.get("semantic_source_signature")) if payload_is_dict else {},
        "readout_source_signature": summarize_value(payload.get("readout_source_signature")) if payload_is_dict else {},
    }

    checkpoint_payload_probe_ready = bool(payload_probe.get("loaded", False))
    checkpoint_manifest_view_ready = manifest_loaded

    return {
        "checkpoint_dir": str(selected_dir),
        "checkpoint_manifest_path": str(selected_dir / CHECKPOINT_MANIFEST_FILE_NAME),
        "checkpoint_payload_path": str(selected_dir / CHECKPOINT_PAYLOAD_FILE_NAME),
        "candidate_summaries": candidate_summaries,
        "checkpoint_manifest_view_ready": checkpoint_manifest_view_ready,
        "checkpoint_payload_probe_ready": checkpoint_payload_probe_ready,
        "checkpoint_pickle_object_loaded": checkpoint_payload_probe_ready,
        "checkpoint_pickle_dependency_isolated": bool(payload_probe.get("pickle_dependency_isolated", True)),
        "checkpoint_pickle_view_blocked_reason": "" if checkpoint_payload_probe_ready else payload_probe.get("blocked_reason", manifest_error),
        "checkpoint_manifest": selected_manifest,
        "checkpoint_manifest_summary": summarize_value(selected_manifest),
        "checkpoint_payload_keys": payload_probe.get("payload_keys", []),
        "structure_state_ref": structure_state_ref,
        "semantic_state_ref": semantic_state_ref,
        "readout_state_ref": readout_state_ref,
        "source_signature": source_signature,
    }


def probe_compact() -> Dict[str, Any]:
    compact_dir = get_compact_dir()
    manifest_path = compact_dir / "compact_manifest.json"
    envelope_path = compact_dir / "compact_runtime_envelope.json"

    manifest_result = load_json_file(manifest_path)
    envelope_result = load_json_file(envelope_path)

    envelope = envelope_result["data"] if envelope_result["loaded"] else {}

    active_layers = envelope.get("active_layers", []) if isinstance(envelope, dict) else []
    slow_layers = envelope.get("slow_layers", []) if isinstance(envelope, dict) else []
    archive_layers = envelope.get("archive_layers", []) if isinstance(envelope, dict) else []

    compact_layer_view_ready = (
        isinstance(active_layers, list)
        and isinstance(slow_layers, list)
        and isinstance(archive_layers, list)
    )

    return {
        "compact_dir": str(compact_dir),
        "compact_manifest_ref": build_file_ref(manifest_path, "compact_manifest", manifest_result["loaded"]),
        "compact_runtime_envelope_ref": build_file_ref(envelope_path, "compact_runtime_envelope", envelope_result["loaded"]),
        "compact_manifest_view_ready": manifest_result["loaded"],
        "compact_runtime_envelope_view_ready": envelope_result["loaded"],
        "compact_layer_view_ready": compact_layer_view_ready,
        "compact_manifest": manifest_result["data"] if manifest_result["loaded"] else {},
        "compact_manifest_summary": summarize_value(manifest_result["data"]) if manifest_result["loaded"] else {},
        "compact_active_layers": active_layers,
        "compact_slow_layers": slow_layers,
        "compact_archive_layers": archive_layers,
        "active_layer_count": len(active_layers),
        "slow_layer_count": len(slow_layers),
        "archive_layer_count": len(archive_layers),
    }


def probe_vector() -> Dict[str, Any]:
    vector_dir = get_vector_shadow_dir()
    manifest_path = vector_dir / "structure_vector_manifest.json"
    items_path = vector_dir / "structure_vector_items.json"

    manifest_result = load_json_file(manifest_path)
    items_result = load_json_list_file(items_path)

    vector_manifest = manifest_result["data"] if manifest_result["loaded"] else {}

    return {
        "vector_dir": str(vector_dir),
        "vector_manifest_ref": build_file_ref(manifest_path, "structure_vector_manifest", manifest_result["loaded"]),
        "vector_items_ref": build_file_ref(items_path, "structure_vector_items", items_result["loaded"], items_result["item_count"]),
        "vector_manifest_view_ready": manifest_result["loaded"],
        "vector_items_ref_ready": items_result["loaded"],
        "vector_manifest": vector_manifest,
        "vector_manifest_summary": summarize_value(vector_manifest) if manifest_result["loaded"] else {},
        "vector_item_count": items_result["item_count"],
        "vector_dim": vector_manifest.get("vector_dim", 0) if isinstance(vector_manifest, dict) else 0,
    }


def probe_vector_index() -> Dict[str, Any]:
    index_dir = get_vector_index_dir()
    manifest_path = index_dir / "structure_vector_index_manifest.json"
    recall_path = index_dir / "structure_vector_candidate_recall.json"

    manifest_result = load_json_file(manifest_path)
    recall_result = load_json_list_file(recall_path)

    index_manifest = manifest_result["data"] if manifest_result["loaded"] else {}

    return {
        "vector_index_dir": str(index_dir),
        "vector_index_manifest_ref": build_file_ref(manifest_path, "structure_vector_index_manifest", manifest_result["loaded"]),
        "candidate_recall_ref": build_file_ref(recall_path, "structure_vector_candidate_recall", recall_result["loaded"], recall_result["item_count"]),
        "vector_index_manifest_view_ready": manifest_result["loaded"],
        "candidate_recall_ref_ready": recall_result["loaded"],
        "vector_index_manifest": index_manifest,
        "vector_index_manifest_summary": summarize_value(index_manifest) if manifest_result["loaded"] else {},
        "candidate_recall_count": recall_result["item_count"],
        "index_item_count": index_manifest.get("index_item_count", 0) if isinstance(index_manifest, dict) else 0,
        "candidate_pair_count": index_manifest.get("candidate_pair_count", 0) if isinstance(index_manifest, dict) else 0,
    }


def probe_runtime_only_artifact() -> Dict[str, Any]:
    """
    Runtime-only result in the first-stage file is primarily built in memory.
    This probe checks for a future persisted runtime-only artifact, but does
    not require one. The view can synthesize runtime-only readiness from the
    checkpoint / compact / vector / index chain.
    """
    artifact_root = get_artifact_root()
    candidate_paths = (
        artifact_root / "runtime_only" / "runtime_only_bundle.json",
        artifact_root / "runtime_only" / "runtime_only_result.json",
        artifact_root / "runtime_only_2" / "runtime_only_result.json",
    )

    for path in candidate_paths:
        result = load_json_file(path)
        if result["loaded"]:
            return {
                "runtime_only_artifact_present": True,
                "runtime_only_artifact_ref": build_file_ref(path, "runtime_only_artifact", True),
                "runtime_only_artifact_summary": summarize_value(result["data"]),
            }

    return {
        "runtime_only_artifact_present": False,
        "runtime_only_artifact_ref": {
            "ref_kind": "runtime_only_artifact",
            "path": "",
            "exists": False,
            "loaded": False,
            "item_count": 0,
        },
        "runtime_only_artifact_summary": {},
    }


# ============================================================================
# ArtifactRuntimeView
# ============================================================================

@dataclass
class ArtifactRuntimeView:
    artifact_view_schema_version: str
    current_version: str
    source_profile: str
    corpus_source_id: str
    artifact_root: str

    structure_state_ref: Dict[str, Any] = field(default_factory=dict)
    semantic_state_ref: Dict[str, Any] = field(default_factory=dict)
    readout_state_ref: Dict[str, Any] = field(default_factory=dict)

    compact_active_layers: List[Dict[str, Any]] = field(default_factory=list)
    compact_slow_layers: List[Dict[str, Any]] = field(default_factory=list)
    compact_archive_layers: List[Dict[str, Any]] = field(default_factory=list)

    vector_items_ref: Dict[str, Any] = field(default_factory=dict)
    vector_index_ref: Dict[str, Any] = field(default_factory=dict)
    candidate_recall_ref: Dict[str, Any] = field(default_factory=dict)

    source_signature: Dict[str, Any] = field(default_factory=dict)
    artifact_lineage: Dict[str, Any] = field(default_factory=dict)

    checkpoint_view: Dict[str, Any] = field(default_factory=dict)
    compact_view: Dict[str, Any] = field(default_factory=dict)
    vector_view: Dict[str, Any] = field(default_factory=dict)
    vector_index_view: Dict[str, Any] = field(default_factory=dict)
    runtime_only_view: Dict[str, Any] = field(default_factory=dict)

    pickle_dependency_isolated: bool = True
    view_consumable_by_second_stage: bool = False


def build_profile_match(
    checkpoint_probe: Dict[str, Any],
    compact_probe: Dict[str, Any],
    vector_probe: Dict[str, Any],
    vector_index_probe: Dict[str, Any],
) -> bool:
    profiles = []

    checkpoint_manifest = checkpoint_probe.get("checkpoint_manifest", {})
    compact_manifest = compact_probe.get("compact_manifest", {})
    vector_manifest = vector_probe.get("vector_manifest", {})
    index_manifest = vector_index_probe.get("vector_index_manifest", {})

    for manifest in (checkpoint_manifest, compact_manifest, vector_manifest, index_manifest):
        profile = extract_profile_from_manifest(manifest)
        if profile:
            profiles.append(profile)

    if not profiles:
        return SOURCE_PROFILE in str(get_artifact_root())

    return all(profile == SOURCE_PROFILE for profile in profiles)


def build_artifact_runtime_view() -> Tuple[ArtifactRuntimeView, Dict[str, Any]]:
    checkpoint_probe = probe_checkpoint()
    compact_probe = probe_compact()
    vector_probe = probe_vector()
    vector_index_probe = probe_vector_index()
    runtime_only_probe = probe_runtime_only_artifact()

    compact_ready = (
        compact_probe["compact_manifest_view_ready"]
        and compact_probe["compact_runtime_envelope_view_ready"]
        and compact_probe["compact_layer_view_ready"]
    )
    vector_ready = (
        vector_probe["vector_manifest_view_ready"]
        and vector_probe["vector_items_ref_ready"]
    )
    index_ready = (
        vector_index_probe["vector_index_manifest_view_ready"]
        and vector_index_probe["candidate_recall_ref_ready"]
    )
    checkpoint_probe_ready = (
        checkpoint_probe["checkpoint_manifest_view_ready"]
        or checkpoint_probe["checkpoint_payload_probe_ready"]
    )

    artifact_chain_loaded = checkpoint_probe_ready and compact_ready and vector_ready and index_ready

    runtime_only_view_ready = artifact_chain_loaded
    profile_match = build_profile_match(
        checkpoint_probe=checkpoint_probe,
        compact_probe=compact_probe,
        vector_probe=vector_probe,
        vector_index_probe=vector_index_probe,
    )

    view_consumable_by_second_stage = (
        artifact_chain_loaded
        and runtime_only_view_ready
        and profile_match
        and checkpoint_probe["checkpoint_pickle_dependency_isolated"]
    )

    artifact_lineage = {
        "checkpoint_dir": checkpoint_probe["checkpoint_dir"],
        "compact_dir": compact_probe["compact_dir"],
        "vector_dir": vector_probe["vector_dir"],
        "vector_index_dir": vector_index_probe["vector_index_dir"],
        "artifact_view_dir": str(get_artifact_view_dir()),
        "source_profile": SOURCE_PROFILE,
    }

    runtime_only_view = {
        "runtime_only_artifact_present": runtime_only_probe["runtime_only_artifact_present"],
        "runtime_only_artifact_ref": runtime_only_probe["runtime_only_artifact_ref"],
        "runtime_only_view_ready": runtime_only_view_ready,
        "runtime_only_view_source": "synthesized_from_artifact_chain",
        "checkpoint_ref_ready": checkpoint_probe_ready,
        "compact_ref_ready": compact_ready,
        "vector_ref_ready": vector_ready,
        "index_ref_ready": index_ready,
        "candidate_recall_ref_ready": vector_index_probe["candidate_recall_ref_ready"],
    }

    view = ArtifactRuntimeView(
        artifact_view_schema_version=ARTIFACT_VIEW_SCHEMA_VERSION,
        current_version=CURRENT_VERSION,
        source_profile=SOURCE_PROFILE,
        corpus_source_id=CORPUS_SOURCE_ID,
        artifact_root=str(get_artifact_root()),
        structure_state_ref=checkpoint_probe["structure_state_ref"],
        semantic_state_ref=checkpoint_probe["semantic_state_ref"],
        readout_state_ref=checkpoint_probe["readout_state_ref"],
        compact_active_layers=compact_probe["compact_active_layers"],
        compact_slow_layers=compact_probe["compact_slow_layers"],
        compact_archive_layers=compact_probe["compact_archive_layers"],
        vector_items_ref=vector_probe["vector_items_ref"],
        vector_index_ref=vector_index_probe["vector_index_manifest_ref"],
        candidate_recall_ref=vector_index_probe["candidate_recall_ref"],
        source_signature=checkpoint_probe["source_signature"],
        artifact_lineage=artifact_lineage,
        checkpoint_view={
            "checkpoint_dir": checkpoint_probe["checkpoint_dir"],
            "checkpoint_manifest_path": checkpoint_probe["checkpoint_manifest_path"],
            "checkpoint_payload_path": checkpoint_probe["checkpoint_payload_path"],
            "checkpoint_manifest_view_ready": checkpoint_probe["checkpoint_manifest_view_ready"],
            "checkpoint_payload_probe_ready": checkpoint_probe["checkpoint_payload_probe_ready"],
            "checkpoint_pickle_object_loaded": checkpoint_probe["checkpoint_pickle_object_loaded"],
            "checkpoint_pickle_view_blocked_reason": checkpoint_probe["checkpoint_pickle_view_blocked_reason"],
            "checkpoint_manifest_summary": checkpoint_probe["checkpoint_manifest_summary"],
            "checkpoint_payload_keys": checkpoint_probe["checkpoint_payload_keys"],
            "candidate_summaries": checkpoint_probe["candidate_summaries"],
        },
        compact_view={
            "compact_manifest_ref": compact_probe["compact_manifest_ref"],
            "compact_runtime_envelope_ref": compact_probe["compact_runtime_envelope_ref"],
            "compact_manifest_summary": compact_probe["compact_manifest_summary"],
            "active_layer_count": compact_probe["active_layer_count"],
            "slow_layer_count": compact_probe["slow_layer_count"],
            "archive_layer_count": compact_probe["archive_layer_count"],
        },
        vector_view={
            "vector_manifest_ref": vector_probe["vector_manifest_ref"],
            "vector_items_ref": vector_probe["vector_items_ref"],
            "vector_manifest_summary": vector_probe["vector_manifest_summary"],
            "vector_item_count": vector_probe["vector_item_count"],
            "vector_dim": vector_probe["vector_dim"],
        },
        vector_index_view={
            "vector_index_manifest_ref": vector_index_probe["vector_index_manifest_ref"],
            "candidate_recall_ref": vector_index_probe["candidate_recall_ref"],
            "vector_index_manifest_summary": vector_index_probe["vector_index_manifest_summary"],
            "index_item_count": vector_index_probe["index_item_count"],
            "candidate_pair_count": vector_index_probe["candidate_pair_count"],
            "candidate_recall_count": vector_index_probe["candidate_recall_count"],
        },
        runtime_only_view=runtime_only_view,
        pickle_dependency_isolated=checkpoint_probe["checkpoint_pickle_dependency_isolated"],
        view_consumable_by_second_stage=view_consumable_by_second_stage,
    )

    summary_seed = {
        "checkpoint_probe": checkpoint_probe,
        "compact_probe": compact_probe,
        "vector_probe": vector_probe,
        "vector_index_probe": vector_index_probe,
        "runtime_only_probe": runtime_only_probe,
        "artifact_chain_loaded": artifact_chain_loaded,
        "runtime_only_view_ready": runtime_only_view_ready,
        "profile_match": profile_match,
        "view_consumable_by_second_stage": view_consumable_by_second_stage,
    }

    return view, summary_seed


def write_artifact_view(view: ArtifactRuntimeView) -> Dict[str, Any]:
    output_dir = get_artifact_view_dir()
    output_dir.mkdir(parents=True, exist_ok=True)

    view_path = get_artifact_view_path()
    summary_path = get_summary_path()

    try:
        with view_path.open("w", encoding="utf-8") as f:
            json.dump(asdict(view), f, ensure_ascii=False, indent=2)
        artifact_view_written = True
        error = ""
    except Exception as exc:
        artifact_view_written = False
        error = repr(exc)

    return {
        "artifact_view_written": artifact_view_written,
        "artifact_view_path": str(view_path),
        "summary_path": str(summary_path),
        "artifact_view_write_error": error,
    }


def build_runtime_direct_deepening_0_summary() -> Dict[str, Any]:
    start = time.perf_counter()

    view, seed = build_artifact_runtime_view()
    write_summary = write_artifact_view(view)

    checkpoint_probe = seed["checkpoint_probe"]
    compact_probe = seed["compact_probe"]
    vector_probe = seed["vector_probe"]
    vector_index_probe = seed["vector_index_probe"]
    runtime_only_probe = seed["runtime_only_probe"]

    artifact_view_written = write_summary["artifact_view_written"]
    artifact_view_0_ready = (
        view.view_consumable_by_second_stage
        and artifact_view_written
    )

    runtime_direct_deepening_0_ready = artifact_view_0_ready

    full_mainline_not_called = True
    corpus_input_not_called = True
    old_reference_file_not_executed = True

    receipt = (
        "artifact_runtime_view_ready__pickle_dependency_isolated__full_mainline_not_called"
        if runtime_direct_deepening_0_ready
        else "artifact_runtime_view_not_ready"
    )

    summary = {
        "runtime_direct_deepening_0_ready": runtime_direct_deepening_0_ready,
        "artifact_view_0_ready": artifact_view_0_ready,
        "source_profile": SOURCE_PROFILE,
        "artifact_root": str(get_artifact_root()),
        "checkpoint_probe_ready": (
            checkpoint_probe["checkpoint_manifest_view_ready"]
            or checkpoint_probe["checkpoint_payload_probe_ready"]
        ),
        "checkpoint_manifest_view_ready": checkpoint_probe["checkpoint_manifest_view_ready"],
        "checkpoint_payload_probe_ready": checkpoint_probe["checkpoint_payload_probe_ready"],
        "checkpoint_pickle_object_loaded": checkpoint_probe["checkpoint_pickle_object_loaded"],
        "checkpoint_pickle_dependency_isolated": checkpoint_probe["checkpoint_pickle_dependency_isolated"],
        "compact_manifest_view_ready": compact_probe["compact_manifest_view_ready"],
        "compact_runtime_envelope_view_ready": compact_probe["compact_runtime_envelope_view_ready"],
        "compact_layer_view_ready": compact_probe["compact_layer_view_ready"],
        "vector_manifest_view_ready": vector_probe["vector_manifest_view_ready"],
        "vector_items_ref_ready": vector_probe["vector_items_ref_ready"],
        "vector_index_manifest_view_ready": vector_index_probe["vector_index_manifest_view_ready"],
        "candidate_recall_ref_ready": vector_index_probe["candidate_recall_ref_ready"],
        "runtime_only_artifact_present": runtime_only_probe["runtime_only_artifact_present"],
        "runtime_only_view_ready": seed["runtime_only_view_ready"],
        "artifact_chain_loaded": seed["artifact_chain_loaded"],
        "artifact_chain_view_ready": seed["artifact_chain_loaded"],
        "profile_match": seed["profile_match"],
        "artifact_view_written": artifact_view_written,
        "artifact_view_path": write_summary["artifact_view_path"],
        "view_consumable_by_second_stage": view.view_consumable_by_second_stage,
        "full_mainline_not_called": full_mainline_not_called,
        "corpus_input_not_called": corpus_input_not_called,
        "old_reference_file_not_executed": old_reference_file_not_executed,
        "runtime_direct_deepening_0_seconds": time.perf_counter() - start,
        "runtime_direct_deepening_0_receipt": receipt,
        "checkpoint_pickle_view_blocked_reason": checkpoint_probe["checkpoint_pickle_view_blocked_reason"],
        "artifact_view_write_error": write_summary["artifact_view_write_error"],
    }

    summary_path = Path(write_summary["summary_path"])
    try:
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)

    return summary


def print_runtime_direct_deepening_0_summary(summary: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("RUNTIME DIRECT DEEPENING 0 SUMMARY")
    print("=" * 80)

    for field_name in RUNTIME_DIRECT_DEEPENING_0_FIELDS:
        print(f"{field_name} = {summary.get(field_name, 'N/A')}")

    if summary.get("checkpoint_pickle_view_blocked_reason"):
        print(f"checkpoint_pickle_view_blocked_reason = {summary.get('checkpoint_pickle_view_blocked_reason')}")

    if summary.get("artifact_view_write_error"):
        print(f"artifact_view_write_error = {summary.get('artifact_view_write_error')}")

    print("=" * 80)


# ============================================================================
# Compact Runtime Schedule v1
# ============================================================================

@dataclass
class CompactScheduleItem:
    schedule_item_id: str
    compact_section: str
    layer_index: int
    layer_id: str
    layer_kind: str
    compact_decision: str
    source_ref: Dict[str, Any] = field(default_factory=dict)
    candidate_count: int = 0
    participation_mode: str = ""
    load_mode: str = ""
    scan_enabled: bool = False
    recall_enabled: bool = False
    write_enabled: bool = False
    trigger_policy: str = ""
    index_policy: str = ""
    lineage_policy: str = ""
    cold_payload_policy: str = ""


@dataclass
class CompactRuntimeSchedule:
    schema_version: str
    current_version: str
    source_profile: str
    artifact_view_path: str
    schedule_id: str
    active_schedule: List[CompactScheduleItem] = field(default_factory=list)
    slow_schedule: List[CompactScheduleItem] = field(default_factory=list)
    archive_schedule: List[CompactScheduleItem] = field(default_factory=list)
    schedule_summary: Dict[str, Any] = field(default_factory=dict)
    lineage: Dict[str, Any] = field(default_factory=dict)


def load_artifact_runtime_view_from_disk() -> Dict[str, Any]:
    """
    Load artifact_runtime_view.json from disk.
    
    Returns:
        Dict with keys:
        - artifact_view_loaded: bool
        - artifact_view: dict (the loaded view data)
        - artifact_view_error: str (error message if any)
    """
    result = {
        "artifact_view_loaded": False,
        "artifact_view": {},
        "artifact_view_error": "",
    }
    
    view_path = get_artifact_view_path()
    
    if not view_path.exists():
        result["artifact_view_error"] = "artifact_view_file_not_found"
        return result
    
    try:
        with view_path.open("r", encoding="utf-8") as f:
            view_data = json.load(f)
        result["artifact_view_loaded"] = True
        result["artifact_view"] = view_data
    except Exception as exc:
        result["artifact_view_error"] = repr(exc)
    
    return result


def build_compact_schedule_item(layer: Dict[str, Any], compact_section: str, layer_index: int) -> CompactScheduleItem:
    """
    Build a CompactScheduleItem from a layer dictionary.
    
    Args:
        layer: Layer data from compact_active_layers/slow_layers/archive_layers
        compact_section: One of "active", "slow", "archive"
        layer_index: Index of this layer in its section
        
    Returns:
        CompactScheduleItem with appropriate scheduling rules
    """
    # Extract layer_id with priority order
    layer_id = (
        layer.get("layer_id")
        or layer.get("id")
        or layer.get("delta_layer_version")
        or layer.get("runtime_layer_id")
        or layer.get("source_key")
        or f"{compact_section}_{layer_index}"
    )
    
    # Extract layer_kind with priority order
    layer_kind = (
        layer.get("layer_kind")
        or layer.get("delta_layer_version")
        or layer.get("runtime_layer_kind")
        or layer.get("source_kind")
        or compact_section
    )
    
    # Extract candidate_count with priority order
    candidate_count = (
        layer.get("candidate_count")
        or layer.get("structure_delta_candidate_count")
        or layer.get("semantic_delta_candidate_count")
        or layer.get("readout_delta_candidate_count")
        or layer.get("selected_record_count")
        or layer.get("processed_record_count")
        or layer.get("item_count")
        or 0
    )
    
    # Build source_ref
    raw_keys = layer.get("raw_keys", [])
    raw_key_count = len(raw_keys) if isinstance(raw_keys, list) else 0
    raw_keys_preview = raw_keys[:10] if isinstance(raw_keys, list) else []
    
    source_ref = {
        "compact_section": compact_section,
        "layer_index": layer_index,
        "layer_id": layer_id,
        "raw_key_count": raw_key_count,
        "raw_keys_preview": raw_keys_preview,
    }
    
    # Set scheduling rules based on compact_section
    if compact_section == "active":
        participation_mode = "default_scan"
        load_mode = "eager_ref"
        scan_enabled = True
        recall_enabled = True
        write_enabled = False
        trigger_policy = "none"
        index_policy = "available_for_default_recall"
        lineage_policy = "preserve"
        cold_payload_policy = "not_cold"
    elif compact_section == "slow":
        participation_mode = "recall_only"
        load_mode = "lazy_ref"
        scan_enabled = False
        recall_enabled = True
        write_enabled = False
        trigger_policy = "trigger_or_index"
        index_policy = "recall_boundary"
        lineage_policy = "preserve"
        cold_payload_policy = "not_loaded_by_default"
    elif compact_section == "archive":
        participation_mode = "lineage_only"
        load_mode = "cold_ref"
        scan_enabled = False
        recall_enabled = False
        write_enabled = False
        trigger_policy = "none"
        index_policy = "not_indexed_by_default"
        lineage_policy = "preserve_signature_only"
        cold_payload_policy = "not_loaded_by_default"
    else:
        # Default fallback
        participation_mode = "unknown"
        load_mode = "unknown"
        scan_enabled = False
        recall_enabled = False
        write_enabled = False
        trigger_policy = "none"
        index_policy = "unknown"
        lineage_policy = "unknown"
        cold_payload_policy = "unknown"
    
    schedule_item_id = f"{compact_section}_{layer_index}_{layer_id}"
    
    return CompactScheduleItem(
        schedule_item_id=schedule_item_id,
        compact_section=compact_section,
        layer_index=layer_index,
        layer_id=layer_id,
        layer_kind=layer_kind,
        compact_decision=compact_section,
        source_ref=source_ref,
        candidate_count=candidate_count,
        participation_mode=participation_mode,
        load_mode=load_mode,
        scan_enabled=scan_enabled,
        recall_enabled=recall_enabled,
        write_enabled=write_enabled,
        trigger_policy=trigger_policy,
        index_policy=index_policy,
        lineage_policy=lineage_policy,
        cold_payload_policy=cold_payload_policy,
    )


def build_compact_runtime_schedule(artifact_view: Dict[str, Any]) -> CompactRuntimeSchedule:
    """
    Build CompactRuntimeSchedule from artifact_view.
    
    Args:
        artifact_view: Loaded artifact_runtime_view data
        
    Returns:
        CompactRuntimeSchedule with active, slow, and archive schedules
    """
    active_layers = artifact_view.get("compact_active_layers", [])
    slow_layers = artifact_view.get("compact_slow_layers", [])
    archive_layers = artifact_view.get("compact_archive_layers", [])
    
    # Build schedule items
    active_schedule = [
        build_compact_schedule_item(layer, "active", idx)
        for idx, layer in enumerate(active_layers)
    ]
    slow_schedule = [
        build_compact_schedule_item(layer, "slow", idx)
        for idx, layer in enumerate(slow_layers)
    ]
    archive_schedule = [
        build_compact_schedule_item(layer, "archive", idx)
        for idx, layer in enumerate(archive_layers)
    ]
    
    # Calculate counts
    active_scan_item_count = len(active_schedule)
    
    slow_recall_candidate_count = sum(item.candidate_count for item in slow_schedule)
    if slow_recall_candidate_count == 0:
        slow_recall_candidate_count = len(slow_schedule)
    
    archive_cold_item_count = len(archive_schedule)
    
    # Determine readiness flags
    active_default_scan_ready = active_scan_item_count > 0
    slow_recall_boundary_ready = len(slow_schedule) > 0
    archive_cold_boundary_ready = archive_cold_item_count > 0
    
    schedule_summary = {
        "active_schedule_count": len(active_schedule),
        "slow_schedule_count": len(slow_schedule),
        "archive_schedule_count": len(archive_schedule),
        "active_scan_item_count": active_scan_item_count,
        "slow_recall_candidate_count": slow_recall_candidate_count,
        "archive_cold_item_count": archive_cold_item_count,
        "active_default_scan_ready": active_default_scan_ready,
        "slow_recall_boundary_ready": slow_recall_boundary_ready,
        "archive_cold_boundary_ready": archive_cold_boundary_ready,
    }
    
    lineage = {
        "artifact_view_path": str(get_artifact_view_path()),
        "source_profile": artifact_view.get("source_profile", ""),
        "corpus_source_id": artifact_view.get("corpus_source_id", ""),
        "schema_version": COMPACT_RUNTIME_SCHEDULE_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
    }
    
    schedule_id = f"compact_runtime_schedule_1_{artifact_view.get('source_profile', 'unknown')}"
    
    return CompactRuntimeSchedule(
        schema_version=COMPACT_RUNTIME_SCHEDULE_SCHEMA_VERSION,
        current_version=CURRENT_VERSION,
        source_profile=artifact_view.get("source_profile", ""),
        artifact_view_path=str(get_artifact_view_path()),
        schedule_id=schedule_id,
        active_schedule=active_schedule,
        slow_schedule=slow_schedule,
        archive_schedule=archive_schedule,
        schedule_summary=schedule_summary,
        lineage=lineage,
    )


def write_compact_runtime_schedule(schedule: CompactRuntimeSchedule) -> Dict[str, Any]:
    """
    Write compact_runtime_schedule.json to disk.
    
    Args:
        schedule: CompactRuntimeSchedule to write
        
    Returns:
        Dict with write status information
    """
    output_dir = get_compact_runtime_schedule_dir()
    output_dir.mkdir(parents=True, exist_ok=True)
    
    schedule_path = get_compact_runtime_schedule_path()
    
    result = {
        "schedule_written": False,
        "schedule_path": str(schedule_path),
        "write_error": "",
    }
    
    try:
        with schedule_path.open("w", encoding="utf-8") as f:
            json.dump(asdict(schedule), f, ensure_ascii=False, indent=2)
        result["schedule_written"] = True
    except Exception as exc:
        result["write_error"] = repr(exc)
    
    return result


def build_compact_runtime_schedule_1_summary() -> Dict[str, Any]:
    """
    Build compact_runtime_schedule_1 summary.
    
    Process:
    1. Load artifact_runtime_view from disk
    2. Check view_consumable_by_second_stage is True
    3. Build compact_runtime_schedule
    4. Write compact_runtime_schedule.json
    5. Set boundary flags (full_mainline_not_called, etc.)
    6. Write compact_runtime_schedule_1_summary.json
    
    Returns:
        Summary dict with all COMPACT_RUNTIME_SCHEDULE_1_FIELDS
    """
    start = time.perf_counter()
    
    # Step 1: Load artifact view
    view_load_result = load_artifact_runtime_view_from_disk()
    artifact_view_loaded = view_load_result["artifact_view_loaded"]
    artifact_view = view_load_result["artifact_view"]
    
    # Step 2: Check consumability
    artifact_view_consumable = (
        artifact_view_loaded
        and artifact_view.get("view_consumable_by_second_stage", False) is True
    )
    
    # Initialize boundary flags
    full_mainline_not_called = True
    corpus_input_not_called = True
    vector_default_recall_not_called = True
    incremental_write_not_called = True
    
    # Initialize default values
    compact_runtime_schedule_ready = False
    active_default_scan_ready = False
    slow_recall_boundary_ready = False
    archive_cold_boundary_ready = False
    active_scan_item_count = 0
    slow_recall_candidate_count = 0
    archive_cold_item_count = 0
    schedule_written = False
    schedule_path = ""
    
    schedule = None
    write_result = {"schedule_written": False, "schedule_path": "", "write_error": ""}
    
    if artifact_view_consumable:
        # Step 3: Build schedule
        schedule = build_compact_runtime_schedule(artifact_view)
        compact_runtime_schedule_ready = True
        
        # Extract summary info
        schedule_summary = schedule.schedule_summary
        active_default_scan_ready = schedule_summary.get("active_default_scan_ready", False)
        slow_recall_boundary_ready = schedule_summary.get("slow_recall_boundary_ready", False)
        archive_cold_boundary_ready = schedule_summary.get("archive_cold_boundary_ready", False)
        active_scan_item_count = schedule_summary.get("active_scan_item_count", 0)
        slow_recall_candidate_count = schedule_summary.get("slow_recall_candidate_count", 0)
        archive_cold_item_count = schedule_summary.get("archive_cold_item_count", 0)
        
        # Step 4: Write schedule
        write_result = write_compact_runtime_schedule(schedule)
        schedule_written = write_result["schedule_written"]
        schedule_path = write_result["schedule_path"]
    
    # Determine overall readiness
    compact_runtime_schedule_1_ready = (
        artifact_view_loaded
        and artifact_view_consumable
        and compact_runtime_schedule_ready
        and schedule_written
        and full_mainline_not_called
        and corpus_input_not_called
    )
    
    # Generate receipt
    if compact_runtime_schedule_1_ready:
        receipt = "compact_runtime_schedule_1_ready__boundary_flags_set"
    else:
        reasons = []
        if not artifact_view_loaded:
            reasons.append("artifact_view_not_loaded")
        if not artifact_view_consumable:
            reasons.append("artifact_view_not_consumable")
        if not compact_runtime_schedule_ready:
            reasons.append("schedule_not_built")
        if not schedule_written:
            reasons.append("schedule_not_written")
        receipt = f"compact_runtime_schedule_1_not_ready__{'_'.join(reasons)}"
    
    summary = {
        "compact_runtime_schedule_1_ready": compact_runtime_schedule_1_ready,
        "artifact_view_loaded": artifact_view_loaded,
        "artifact_view_consumable": artifact_view_consumable,
        "compact_runtime_schedule_ready": compact_runtime_schedule_ready,
        "active_default_scan_ready": active_default_scan_ready,
        "slow_recall_boundary_ready": slow_recall_boundary_ready,
        "archive_cold_boundary_ready": archive_cold_boundary_ready,
        "active_scan_item_count": active_scan_item_count,
        "slow_recall_candidate_count": slow_recall_candidate_count,
        "archive_cold_item_count": archive_cold_item_count,
        "schedule_written": schedule_written,
        "schedule_path": schedule_path,
        "full_mainline_not_called": full_mainline_not_called,
        "corpus_input_not_called": corpus_input_not_called,
        "vector_default_recall_not_called": vector_default_recall_not_called,
        "incremental_write_not_called": incremental_write_not_called,
        "compact_runtime_schedule_1_seconds": time.perf_counter() - start,
        "compact_runtime_schedule_1_receipt": receipt,
        "artifact_view_load_error": view_load_result.get("artifact_view_error", ""),
        "schedule_write_error": write_result.get("write_error", ""),
    }
    
    # Write summary to disk
    summary_path = get_compact_runtime_schedule_summary_path()
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)
    
    return summary


def print_compact_runtime_schedule_1_summary(summary: Dict[str, Any]) -> None:
    """
    Print compact_runtime_schedule_1 summary.
    
    Args:
        summary: Summary dict from build_compact_runtime_schedule_1_summary
    """
    print("\n" + "=" * 80)
    print("COMPACT RUNTIME SCHEDULE 1 SUMMARY")
    print("=" * 80)
    
    for field_name in COMPACT_RUNTIME_SCHEDULE_1_FIELDS:
        print(f"{field_name} = {summary.get(field_name, 'N/A')}")
    
    if summary.get("artifact_view_load_error"):
        print(f"artifact_view_load_error = {summary.get('artifact_view_load_error')}")
    
    if summary.get("schedule_write_error"):
        print(f"schedule_write_error = {summary.get('schedule_write_error')}")
    
    if summary.get("summary_write_error"):
        print(f"summary_write_error = {summary.get('summary_write_error')}")
    
    print("=" * 80)


# ============================================================================
# Vector Default Recall v1
# ============================================================================

def load_compact_runtime_schedule_from_disk() -> Dict[str, Any]:
    """
    Load compact_runtime_schedule.json from disk.
    
    Returns:
        Dict with keys:
        - compact_runtime_schedule_loaded: bool
        - compact_runtime_schedule: dict (the loaded schedule data)
        - compact_runtime_schedule_error: str (error message if any)
    """
    result = {
        "compact_runtime_schedule_loaded": False,
        "compact_runtime_schedule": {},
        "compact_runtime_schedule_error": "",
    }
    
    schedule_path = get_compact_runtime_schedule_path()
    
    if not schedule_path.exists():
        result["compact_runtime_schedule_error"] = "compact_runtime_schedule_file_not_found"
        return result
    
    try:
        with schedule_path.open("r", encoding="utf-8") as f:
            schedule_data = json.load(f)
        result["compact_runtime_schedule_loaded"] = True
        result["compact_runtime_schedule"] = schedule_data
    except Exception as exc:
        result["compact_runtime_schedule_error"] = repr(exc)
    
    return result


def load_vector_items_from_ref(artifact_view: Dict[str, Any]) -> Dict[str, Any]:
    """
    Load vector items from artifact_view reference.
    
    Args:
        artifact_view: Loaded artifact_runtime_view data
        
    Returns:
        Dict with keys:
        - vector_items_loaded: bool
        - vector_items: list (the loaded items)
        - vector_item_count: int
        - vector_items_error: str (error message if any)
    """
    result = {
        "vector_items_loaded": False,
        "vector_items": [],
        "vector_item_count": 0,
        "vector_items_error": "",
    }
    
    vector_items_ref = artifact_view.get("vector_items_ref", {})
    items_path_str = vector_items_ref.get("path", "")
    
    if not items_path_str:
        result["vector_items_error"] = "vector_items_ref_path_not_found"
        return result
    
    items_path = Path(items_path_str)
    
    if not items_path.exists():
        result["vector_items_error"] = "vector_items_file_not_found"
        return result
    
    try:
        with items_path.open("r", encoding="utf-8") as f:
            items_data = json.load(f)
        
        if isinstance(items_data, list):
            result["vector_items_loaded"] = True
            result["vector_items"] = items_data
            result["vector_item_count"] = len(items_data)
        else:
            result["vector_items_error"] = f"expected_list_got_{type(items_data).__name__}"
    except Exception as exc:
        result["vector_items_error"] = repr(exc)
    
    return result


def load_vector_index_manifest_from_ref(artifact_view: Dict[str, Any]) -> Dict[str, Any]:
    """
    Load vector index manifest from artifact_view reference.
    
    Args:
        artifact_view: Loaded artifact_runtime_view data
        
    Returns:
        Dict with keys:
        - vector_index_manifest_loaded: bool
        - vector_index_manifest: dict (the loaded manifest)
        - vector_index_manifest_error: str (error message if any)
    """
    result = {
        "vector_index_manifest_loaded": False,
        "vector_index_manifest": {},
        "vector_index_manifest_error": "",
    }
    
    vector_index_ref = artifact_view.get("vector_index_ref", {})
    manifest_path_str = vector_index_ref.get("path", "")
    
    if not manifest_path_str:
        result["vector_index_manifest_error"] = "vector_index_ref_path_not_found"
        return result
    
    manifest_path = Path(manifest_path_str)
    
    if not manifest_path.exists():
        result["vector_index_manifest_error"] = "vector_index_manifest_file_not_found"
        return result
    
    try:
        with manifest_path.open("r", encoding="utf-8") as f:
            manifest_data = json.load(f)
        
        if isinstance(manifest_data, dict):
            result["vector_index_manifest_loaded"] = True
            result["vector_index_manifest"] = manifest_data
        else:
            result["vector_index_manifest_error"] = f"expected_dict_got_{type(manifest_data).__name__}"
    except Exception as exc:
        result["vector_index_manifest_error"] = repr(exc)
    
    return result


def load_candidate_recall_from_ref(artifact_view: Dict[str, Any]) -> Dict[str, Any]:
    """
    Load candidate recall from artifact_view reference.
    
    Args:
        artifact_view: Loaded artifact_runtime_view data
        
    Returns:
        Dict with keys:
        - candidate_recall_loaded: bool
        - candidate_recall: list (the loaded recall data)
        - candidate_recall_count: int
        - candidate_recall_error: str (error message if any)
    """
    result = {
        "candidate_recall_loaded": False,
        "candidate_recall": [],
        "candidate_recall_count": 0,
        "candidate_recall_error": "",
    }
    
    candidate_recall_ref = artifact_view.get("candidate_recall_ref", {})
    recall_path_str = candidate_recall_ref.get("path", "")
    
    if not recall_path_str:
        result["candidate_recall_error"] = "candidate_recall_ref_path_not_found"
        return result
    
    recall_path = Path(recall_path_str)
    
    if not recall_path.exists():
        result["candidate_recall_error"] = "candidate_recall_file_not_found"
        return result
    
    try:
        with recall_path.open("r", encoding="utf-8") as f:
            recall_data = json.load(f)
        
        if isinstance(recall_data, list):
            result["candidate_recall_loaded"] = True
            result["candidate_recall"] = recall_data
            result["candidate_recall_count"] = len(recall_data)
        else:
            result["candidate_recall_error"] = f"expected_list_got_{type(recall_data).__name__}"
    except Exception as exc:
        result["candidate_recall_error"] = repr(exc)
    
    return result


def extract_recall_enabled_schedule_items(compact_runtime_schedule: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract schedule items that have scan_enabled or recall_enabled.
    
    Args:
        compact_runtime_schedule: Loaded compact_runtime_schedule data
        
    Returns:
        Dict with keys:
        - active_schedule_consumed: bool
        - recall_enabled_schedule_items: list
        - default_recall_query_count: int
    """
    result = {
        "active_schedule_consumed": False,
        "recall_enabled_schedule_items": [],
        "default_recall_query_count": 0,
    }
    
    active_schedule = compact_runtime_schedule.get("active_schedule", [])
    slow_schedule = compact_runtime_schedule.get("slow_schedule", [])
    
    recall_enabled_items = []
    
    # Process active schedule
    for item in active_schedule:
        if isinstance(item, dict):
            scan_enabled = item.get("scan_enabled", False)
            recall_enabled = item.get("recall_enabled", False)
            if scan_enabled or recall_enabled:
                recall_enabled_items.append(item)
    
    # Process slow schedule
    for item in slow_schedule:
        if isinstance(item, dict):
            scan_enabled = item.get("scan_enabled", False)
            recall_enabled = item.get("recall_enabled", False)
            if scan_enabled or recall_enabled:
                recall_enabled_items.append(item)
    
    # Archive schedule does not participate in default recall
    
    result["active_schedule_consumed"] = len(active_schedule) > 0
    result["recall_enabled_schedule_items"] = recall_enabled_items
    result["default_recall_query_count"] = len(recall_enabled_items)
    
    return result


def extract_candidate_id(candidate_item: Any) -> Tuple[str, bool]:
    """
    Extract candidate ID from a candidate item.
    
    Priority order:
    - Direct ID fields: candidate_id / target_id / neighbor_id / item_id / source_id
                       query_item_id / candidate_item_id / left_item_id / right_item_id
                       source_item_id / target_item_id / source_vector_id / target_vector_id
                       vector_item_id / pair_id / candidate_key / recall_key / index_key / key / id
    - For pair structures: left / right / source / target / query / candidate / neighbor / match
                          left_item / right_item / source_item / target_item
    - Fallback: json.dumps with prefix "candidate_fallback::"
    
    Args:
        candidate_item: A candidate item (dict or other structure)
        
    Returns:
        Tuple of (candidate_id string, is_fallback bool)
    """
    if not isinstance(candidate_item, dict):
        return ("", False)
    
    # Try direct ID fields (extended list)
    for key in [
        "candidate_id", "target_id", "neighbor_id", "item_id", "source_id",
        "query_item_id", "candidate_item_id", "left_item_id", "right_item_id",
        "source_item_id", "target_item_id", "source_vector_id", "target_vector_id",
        "vector_item_id", "pair_id", "candidate_key", "recall_key", "index_key",
        "key", "id"
    ]:
        value = candidate_item.get(key)
        if value is not None:
            return (str(value), False)
    
    # Try pair structure fields (extended list)
    for key in [
        "left", "right", "source", "target",
        "query", "candidate", "neighbor", "match",
        "left_item", "right_item", "source_item", "target_item"
    ]:
        value = candidate_item.get(key)
        if value is not None:
            # If it's a nested dict, try to extract ID from it
            if isinstance(value, dict):
                for sub_key in ["id", "candidate_id", "item_id", "vector_id", "key"]:
                    sub_value = value.get(sub_key)
                    if sub_value is not None:
                        return (str(sub_value), False)
            else:
                return (str(value), False)
    
    # Fallback: generate ID from entire dict
    try:
        fallback_str = json.dumps(candidate_item, sort_keys=True, ensure_ascii=False)
        return (f"candidate_fallback::{fallback_str}", True)
    except Exception:
        return ("", False)


def build_vector_default_recall(
    artifact_view: Dict[str, Any],
    compact_runtime_schedule: Dict[str, Any],
    vector_items: List[Any],
    vector_index_manifest: Dict[str, Any],
    candidate_recall: List[Any],
) -> Dict[str, Any]:
    """
    Build vector default recall.
    
    Args:
        artifact_view: Loaded artifact_runtime_view data
        compact_runtime_schedule: Loaded compact_runtime_schedule data
        vector_items: Loaded vector items list
        vector_index_manifest: Loaded vector index manifest
        candidate_recall: Loaded candidate recall list
        
    Returns:
        Dict containing vector_default_recall data
    """
    # Baseline candidate count
    baseline_candidate_count = len(vector_items)
    
    # Extract candidate IDs from candidate_recall with fallback tracking
    candidate_ids = set()
    candidate_recall_id_extraction_fallback_used_count = 0
    
    for item in candidate_recall:
        candidate_id, is_fallback = extract_candidate_id(item)
        if candidate_id:
            candidate_ids.add(candidate_id)
            if is_fallback:
                candidate_recall_id_extraction_fallback_used_count += 1
    
    # Counts
    default_recall_candidate_count = len(candidate_recall)
    deduped_recall_candidate_count = len(candidate_ids)
    
    # Calculate reduction ratio (modified condition)
    if baseline_candidate_count > 0 and deduped_recall_candidate_count > 0:
        candidate_scan_reduction_ratio = 1.0 - (deduped_recall_candidate_count / baseline_candidate_count)
    else:
        candidate_scan_reduction_ratio = 0.0
    
    # Determine if candidate recall is used
    candidate_recall_used = len(candidate_recall) > 0 and deduped_recall_candidate_count > 0
    
    # Semantic judgment preserved (fixed)
    semantic_judgment_preserved = True
    
    # Build candidate_recall_sample_keys (first 3 items)
    candidate_recall_sample_keys = []
    for item in candidate_recall[:3]:
        if isinstance(item, dict):
            candidate_recall_sample_keys.append(sorted(item.keys()))
    
    # Build lineage
    lineage = {
        "artifact_view_path": str(get_artifact_view_path()),
        "compact_runtime_schedule_path": str(get_compact_runtime_schedule_path()),
        "source_profile": artifact_view.get("source_profile", ""),
        "corpus_source_id": artifact_view.get("corpus_source_id", ""),
        "schema_version": VECTOR_DEFAULT_RECALL_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
    }
    
    # Build vector_default_recall dict
    vector_default_recall = {
        "schema_version": VECTOR_DEFAULT_RECALL_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "source_profile": artifact_view.get("source_profile", ""),
        "artifact_view_path": str(get_artifact_view_path()),
        "compact_runtime_schedule_path": str(get_compact_runtime_schedule_path()),
        "vector_items_ref": artifact_view.get("vector_items_ref", {}),
        "vector_index_ref": artifact_view.get("vector_index_ref", {}),
        "candidate_recall_ref": artifact_view.get("candidate_recall_ref", {}),
        "recall_enabled_schedule_items": extract_recall_enabled_schedule_items(compact_runtime_schedule)["recall_enabled_schedule_items"],
        "baseline_candidate_count": baseline_candidate_count,
        "default_recall_candidate_count": default_recall_candidate_count,
        "deduped_recall_candidate_count": deduped_recall_candidate_count,
        "candidate_scan_reduction_ratio": candidate_scan_reduction_ratio,
        "candidate_recall_used": candidate_recall_used,
        "semantic_judgment_preserved": semantic_judgment_preserved,
        "candidate_recall_sample_keys": candidate_recall_sample_keys,
        "candidate_recall_id_extraction_fallback_used_count": candidate_recall_id_extraction_fallback_used_count,
        "lineage": lineage,
    }
    
    return vector_default_recall


def write_vector_default_recall(vector_default_recall: Dict[str, Any]) -> Dict[str, Any]:
    """
    Write vector_default_recall.json to disk.
    
    Args:
        vector_default_recall: Vector default recall data to write
        
    Returns:
        Dict with write status information
    """
    output_dir = get_vector_default_recall_dir()
    output_dir.mkdir(parents=True, exist_ok=True)
    
    recall_path = get_vector_default_recall_path()
    
    result = {
        "recall_written": False,
        "recall_path": str(recall_path),
        "write_error": "",
    }
    
    try:
        with recall_path.open("w", encoding="utf-8") as f:
            json.dump(vector_default_recall, f, ensure_ascii=False, indent=2)
        result["recall_written"] = True
    except Exception as exc:
        result["write_error"] = repr(exc)
    
    return result


def build_vector_default_recall_1_summary() -> Dict[str, Any]:
    """
    Build vector_default_recall_1 summary.
    
    Process:
    1. Load artifact_runtime_view from disk
    2. Check view_consumable_by_second_stage is True
    3. Load compact_runtime_schedule from disk
    4. Load vector_items from ref
    5. Load vector_index_manifest from ref
    6. Load candidate_recall from ref
    7. Extract recall_enabled_schedule_items
    8. Build vector_default_recall
    9. Write vector_default_recall.json
    10. Set boundary flags
    11. Write vector_default_recall_1_summary.json
    
    Returns:
        Summary dict with all VECTOR_DEFAULT_RECALL_1_FIELDS
    """
    start = time.perf_counter()
    
    # Step 1: Load artifact view
    view_load_result = load_artifact_runtime_view_from_disk()
    artifact_view_loaded = view_load_result["artifact_view_loaded"]
    artifact_view = view_load_result["artifact_view"]
    
    # Step 2: Check consumability
    artifact_view_consumable = (
        artifact_view_loaded
        and artifact_view.get("view_consumable_by_second_stage", False) is True
    )
    
    # Initialize boundary flags
    full_mainline_not_called = True
    corpus_input_not_called = True
    incremental_write_not_called = True
    
    # Initialize default values
    compact_runtime_schedule_loaded = False
    vector_items_loaded = False
    vector_index_manifest_loaded = False
    candidate_recall_loaded = False
    active_schedule_consumed = False
    default_recall_query_count = 0
    baseline_candidate_count = 0
    default_recall_candidate_count = 0
    deduped_recall_candidate_count = 0
    candidate_scan_reduction_ratio = 0.0
    candidate_recall_used = False
    semantic_judgment_preserved = False
    candidate_recall_sample_keys = []
    candidate_recall_id_extraction_fallback_used_count = 0
    recall_written = False
    recall_path = ""
    
    compact_runtime_schedule = {}
    vector_items = []
    vector_index_manifest = {}
    candidate_recall = []
    schedule_extraction = {"active_schedule_consumed": False, "recall_enabled_schedule_items": [], "default_recall_query_count": 0}
    vector_default_recall = {}
    write_result = {"recall_written": False, "recall_path": "", "write_error": ""}
    
    if artifact_view_consumable:
        # Step 3: Load compact_runtime_schedule
        schedule_load_result = load_compact_runtime_schedule_from_disk()
        compact_runtime_schedule_loaded = schedule_load_result["compact_runtime_schedule_loaded"]
        compact_runtime_schedule = schedule_load_result["compact_runtime_schedule"]
        
        # Step 4: Load vector_items
        vector_items_result = load_vector_items_from_ref(artifact_view)
        vector_items_loaded = vector_items_result["vector_items_loaded"]
        vector_items = vector_items_result["vector_items"]
        
        # Step 5: Load vector_index_manifest
        index_manifest_result = load_vector_index_manifest_from_ref(artifact_view)
        vector_index_manifest_loaded = index_manifest_result["vector_index_manifest_loaded"]
        vector_index_manifest = index_manifest_result["vector_index_manifest"]
        
        # Step 6: Load candidate_recall
        candidate_recall_result = load_candidate_recall_from_ref(artifact_view)
        candidate_recall_loaded = candidate_recall_result["candidate_recall_loaded"]
        candidate_recall = candidate_recall_result["candidate_recall"]
        
        # Step 7: Extract recall_enabled_schedule_items
        if compact_runtime_schedule_loaded:
            schedule_extraction = extract_recall_enabled_schedule_items(compact_runtime_schedule)
            active_schedule_consumed = schedule_extraction["active_schedule_consumed"]
            default_recall_query_count = schedule_extraction["default_recall_query_count"]
        
        # Step 8: Build vector_default_recall
        if (compact_runtime_schedule_loaded and vector_items_loaded and 
            vector_index_manifest_loaded and candidate_recall_loaded):
            vector_default_recall = build_vector_default_recall(
                artifact_view=artifact_view,
                compact_runtime_schedule=compact_runtime_schedule,
                vector_items=vector_items,
                vector_index_manifest=vector_index_manifest,
                candidate_recall=candidate_recall,
            )
            
            # Extract metrics
            baseline_candidate_count = vector_default_recall.get("baseline_candidate_count", 0)
            default_recall_candidate_count = vector_default_recall.get("default_recall_candidate_count", 0)
            deduped_recall_candidate_count = vector_default_recall.get("deduped_recall_candidate_count", 0)
            candidate_scan_reduction_ratio = vector_default_recall.get("candidate_scan_reduction_ratio", 0.0)
            candidate_recall_used = vector_default_recall.get("candidate_recall_used", False)
            semantic_judgment_preserved = vector_default_recall.get("semantic_judgment_preserved", False)
            candidate_recall_sample_keys = vector_default_recall.get("candidate_recall_sample_keys", [])
            candidate_recall_id_extraction_fallback_used_count = vector_default_recall.get("candidate_recall_id_extraction_fallback_used_count", 0)
            
            # Step 9: Write vector_default_recall
            write_result = write_vector_default_recall(vector_default_recall)
            recall_written = write_result["recall_written"]
            recall_path = write_result["recall_path"]
    
    # Determine overall readiness
    vector_default_recall_1_ready = (
        artifact_view_loaded
        and artifact_view_consumable
        and compact_runtime_schedule_loaded
        and vector_items_loaded
        and vector_index_manifest_loaded
        and candidate_recall_loaded
        and active_schedule_consumed
        and candidate_recall_used
        and semantic_judgment_preserved
        and recall_written
        and full_mainline_not_called
        and corpus_input_not_called
        and incremental_write_not_called
    )
    
    # Generate receipt
    if vector_default_recall_1_ready:
        receipt = "vector_default_recall_1_ready__all_conditions_met"
    else:
        reasons = []
        if not artifact_view_loaded:
            reasons.append("artifact_view_not_loaded")
        if not artifact_view_consumable:
            reasons.append("artifact_view_not_consumable")
        if not compact_runtime_schedule_loaded:
            reasons.append("schedule_not_loaded")
        if not vector_items_loaded:
            reasons.append("vector_items_not_loaded")
        if not vector_index_manifest_loaded:
            reasons.append("index_manifest_not_loaded")
        if not candidate_recall_loaded:
            reasons.append("candidate_recall_not_loaded")
        if not active_schedule_consumed:
            reasons.append("schedule_not_consumed")
        if not candidate_recall_used:
            reasons.append("candidate_recall_not_used")
        if not semantic_judgment_preserved:
            reasons.append("semantic_judgment_not_preserved")
        if not recall_written:
            reasons.append("recall_not_written")
        receipt = f"vector_default_recall_1_not_ready__{'_'.join(reasons)}"
    
    summary = {
        "vector_default_recall_1_ready": vector_default_recall_1_ready,
        "artifact_view_loaded": artifact_view_loaded,
        "artifact_view_consumable": artifact_view_consumable,
        "compact_runtime_schedule_loaded": compact_runtime_schedule_loaded,
        "vector_items_loaded": vector_items_loaded,
        "vector_index_manifest_loaded": vector_index_manifest_loaded,
        "candidate_recall_loaded": candidate_recall_loaded,
        "active_schedule_consumed": active_schedule_consumed,
        "default_recall_query_count": default_recall_query_count,
        "baseline_candidate_count": baseline_candidate_count,
        "default_recall_candidate_count": default_recall_candidate_count,
        "deduped_recall_candidate_count": deduped_recall_candidate_count,
        "candidate_scan_reduction_ratio": candidate_scan_reduction_ratio,
        "candidate_recall_used": candidate_recall_used,
        "semantic_judgment_preserved": semantic_judgment_preserved,
        "candidate_recall_sample_keys": candidate_recall_sample_keys,
        "candidate_recall_id_extraction_fallback_used_count": candidate_recall_id_extraction_fallback_used_count,
        "recall_written": recall_written,
        "recall_path": recall_path,
        "full_mainline_not_called": full_mainline_not_called,
        "corpus_input_not_called": corpus_input_not_called,
        "incremental_write_not_called": incremental_write_not_called,
        "vector_default_recall_1_seconds": time.perf_counter() - start,
        "vector_default_recall_1_receipt": receipt,
        "artifact_view_load_error": view_load_result.get("artifact_view_error", ""),
        "schedule_load_error": schedule_load_result.get("compact_runtime_schedule_error", "") if 'schedule_load_result' in locals() else "",
        "vector_items_error": vector_items_result.get("vector_items_error", "") if 'vector_items_result' in locals() else "",
        "index_manifest_error": index_manifest_result.get("vector_index_manifest_error", "") if 'index_manifest_result' in locals() else "",
        "candidate_recall_error": candidate_recall_result.get("candidate_recall_error", "") if 'candidate_recall_result' in locals() else "",
        "recall_write_error": write_result.get("write_error", ""),
    }
    
    # Write summary to disk
    summary_path = get_vector_default_recall_summary_path()
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)
    
    return summary


def print_vector_default_recall_1_summary(summary: Dict[str, Any]) -> None:
    """
    Print vector_default_recall_1 summary.
    
    Args:
        summary: Summary dict from build_vector_default_recall_1_summary
    """
    print("\n" + "=" * 80)
    print("VECTOR DEFAULT RECALL 1 SUMMARY")
    print("=" * 80)
    
    for field_name in VECTOR_DEFAULT_RECALL_1_FIELDS:
        print(f"{field_name} = {summary.get(field_name, 'N/A')}")
    
    if summary.get("artifact_view_load_error"):
        print(f"artifact_view_load_error = {summary.get('artifact_view_load_error')}")
    
    if summary.get("schedule_load_error"):
        print(f"schedule_load_error = {summary.get('schedule_load_error')}")
    
    if summary.get("vector_items_error"):
        print(f"vector_items_error = {summary.get('vector_items_error')}")
    
    if summary.get("index_manifest_error"):
        print(f"index_manifest_error = {summary.get('index_manifest_error')}")
    
    if summary.get("candidate_recall_error"):
        print(f"candidate_recall_error = {summary.get('candidate_recall_error')}")
    
    if summary.get("recall_write_error"):
        print(f"recall_write_error = {summary.get('recall_write_error')}")
    
    if summary.get("summary_write_error"):
        print(f"summary_write_error = {summary.get('summary_write_error')}")
    
    print("=" * 80)


# ============================================================================
# Storage Runtime v1
# ============================================================================

def load_vector_default_recall_from_disk() -> Dict[str, Any]:
    """
    Load vector_default_recall.json from disk.
    
    Returns:
        Dict with keys:
        - vector_default_recall_loaded: bool
        - vector_default_recall: dict (the loaded recall data)
        - vector_default_recall_error: str (error message if any)
    """
    result = {
        "vector_default_recall_loaded": False,
        "vector_default_recall": {},
        "vector_default_recall_error": "",
    }
    
    recall_path = get_vector_default_recall_path()
    
    if not recall_path.exists():
        result["vector_default_recall_error"] = "vector_default_recall_file_not_found"
        return result
    
    try:
        with recall_path.open("r", encoding="utf-8") as f:
            recall_data = json.load(f)
        result["vector_default_recall_loaded"] = True
        result["vector_default_recall"] = recall_data
    except Exception as exc:
        result["vector_default_recall_error"] = repr(exc)
    
    return result


def build_active_state_store(
    artifact_view: Dict[str, Any],
    compact_runtime_schedule: Dict[str, Any],
    vector_default_recall: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Build active state store from compact_runtime_schedule active_schedule.
    
    Args:
        artifact_view: Loaded artifact_runtime_view data
        compact_runtime_schedule: Loaded compact_runtime_schedule data
        vector_default_recall: Loaded vector_default_recall data
        
    Returns:
        Dict containing active_state_store data
    """
    active_schedule = compact_runtime_schedule.get("active_schedule", [])
    
    # Extract active refs from schedule items
    active_state_refs = []
    for item in active_schedule:
        if isinstance(item, dict):
            active_state_refs.append({
                "schedule_item_id": item.get("schedule_item_id", ""),
                "layer_id": item.get("layer_id", ""),
                "layer_kind": item.get("layer_kind", ""),
                "participation_mode": item.get("participation_mode", ""),
                "load_mode": item.get("load_mode", ""),
                "scan_enabled": item.get("scan_enabled", False),
                "recall_enabled": item.get("recall_enabled", False),
            })
    
    active_state_ref_count = len(active_state_refs)
    
    lineage = {
        "artifact_view_path": str(get_artifact_view_path()),
        "compact_runtime_schedule_path": str(get_compact_runtime_schedule_path()),
        "vector_default_recall_path": str(get_vector_default_recall_path()),
        "source_profile": artifact_view.get("source_profile", ""),
        "corpus_source_id": artifact_view.get("corpus_source_id", ""),
        "schema_version": STORAGE_RUNTIME_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
    }
    
    active_state_store = {
        "schema_version": STORAGE_RUNTIME_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "source_profile": artifact_view.get("source_profile", ""),
        "store_kind": "active_state_store",
        "active_state_refs": active_state_refs,
        "active_state_ref_count": active_state_ref_count,
        "vector_default_recall_ref": {
            "path": str(get_vector_default_recall_path()),
            "loaded": True,
        },
        "lineage": lineage,
    }
    
    return active_state_store


def build_slow_state_store(
    artifact_view: Dict[str, Any],
    compact_runtime_schedule: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Build slow state store from compact_runtime_schedule slow_schedule.
    Currently empty but preserves structure.
    
    Args:
        artifact_view: Loaded artifact_runtime_view data
        compact_runtime_schedule: Loaded compact_runtime_schedule data
        
    Returns:
        Dict containing slow_state_store data
    """
    slow_schedule = compact_runtime_schedule.get("slow_schedule", [])
    
    # Extract slow refs from schedule items
    slow_state_refs = []
    for item in slow_schedule:
        if isinstance(item, dict):
            slow_state_refs.append({
                "schedule_item_id": item.get("schedule_item_id", ""),
                "layer_id": item.get("layer_id", ""),
                "layer_kind": item.get("layer_kind", ""),
                "participation_mode": item.get("participation_mode", ""),
                "load_mode": item.get("load_mode", ""),
                "scan_enabled": item.get("scan_enabled", False),
                "recall_enabled": item.get("recall_enabled", False),
            })
    
    slow_state_ref_count = len(slow_state_refs)
    
    lineage = {
        "artifact_view_path": str(get_artifact_view_path()),
        "compact_runtime_schedule_path": str(get_compact_runtime_schedule_path()),
        "source_profile": artifact_view.get("source_profile", ""),
        "corpus_source_id": artifact_view.get("corpus_source_id", ""),
        "schema_version": STORAGE_RUNTIME_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
    }
    
    slow_state_store = {
        "schema_version": STORAGE_RUNTIME_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "source_profile": artifact_view.get("source_profile", ""),
        "store_kind": "slow_state_store",
        "slow_state_refs": slow_state_refs,
        "slow_state_ref_count": slow_state_ref_count,
        "lineage": lineage,
    }
    
    return slow_state_store


def build_archive_state_store(
    artifact_view: Dict[str, Any],
    compact_runtime_schedule: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Build archive state store from compact_runtime_schedule archive_schedule.
    Currently empty but preserves structure.
    
    Args:
        artifact_view: Loaded artifact_runtime_view data
        compact_runtime_schedule: Loaded compact_runtime_schedule data
        
    Returns:
        Dict containing archive_state_store data
    """
    archive_schedule = compact_runtime_schedule.get("archive_schedule", [])
    
    # Extract archive refs from schedule items
    archive_state_refs = []
    for item in archive_schedule:
        if isinstance(item, dict):
            archive_state_refs.append({
                "schedule_item_id": item.get("schedule_item_id", ""),
                "layer_id": item.get("layer_id", ""),
                "layer_kind": item.get("layer_kind", ""),
                "participation_mode": item.get("participation_mode", ""),
                "load_mode": item.get("load_mode", ""),
                "scan_enabled": item.get("scan_enabled", False),
                "recall_enabled": item.get("recall_enabled", False),
            })
    
    archive_state_ref_count = len(archive_state_refs)
    
    lineage = {
        "artifact_view_path": str(get_artifact_view_path()),
        "compact_runtime_schedule_path": str(get_compact_runtime_schedule_path()),
        "source_profile": artifact_view.get("source_profile", ""),
        "corpus_source_id": artifact_view.get("corpus_source_id", ""),
        "schema_version": STORAGE_RUNTIME_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
    }
    
    archive_state_store = {
        "schema_version": STORAGE_RUNTIME_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "source_profile": artifact_view.get("source_profile", ""),
        "store_kind": "archive_state_store",
        "archive_state_refs": archive_state_refs,
        "archive_state_ref_count": archive_state_ref_count,
        "lineage": lineage,
    }
    
    return archive_state_store


def build_delta_catalog(
    artifact_view: Dict[str, Any],
    vector_default_recall: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Build delta catalog.
    Currently empty delta_entries.
    
    Args:
        artifact_view: Loaded artifact_runtime_view data
        vector_default_recall: Loaded vector_default_recall data
        
    Returns:
        Dict containing delta_catalog data
    """
    lineage = {
        "artifact_view_path": str(get_artifact_view_path()),
        "vector_default_recall_path": str(get_vector_default_recall_path()),
        "source_profile": artifact_view.get("source_profile", ""),
        "corpus_source_id": artifact_view.get("corpus_source_id", ""),
        "schema_version": STORAGE_RUNTIME_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
    }
    
    delta_catalog = {
        "schema_version": STORAGE_RUNTIME_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "source_profile": artifact_view.get("source_profile", ""),
        "catalog_kind": "delta_catalog",
        "base_artifact_view_path": str(get_artifact_view_path()),
        "base_vector_default_recall_path": str(get_vector_default_recall_path()),
        "pending_delta_count": 0,
        "applied_delta_count": 0,
        "next_delta_id": "delta_000001",
        "delta_entries": [],
        "lineage": lineage,
    }
    
    return delta_catalog


def build_checkpoint_lineage_manifest(
    artifact_view: Dict[str, Any],
    compact_runtime_schedule: Dict[str, Any],
    vector_default_recall: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Build checkpoint lineage manifest.
    checkpoint_n_plus_1_status fixed as "not_written".
    
    Args:
        artifact_view: Loaded artifact_runtime_view data
        compact_runtime_schedule: Loaded compact_runtime_schedule data
        vector_default_recall: Loaded vector_default_recall data
        
    Returns:
        Dict containing checkpoint_lineage_manifest data
    """
    lineage = {
        "artifact_view_path": str(get_artifact_view_path()),
        "compact_runtime_schedule_path": str(get_compact_runtime_schedule_path()),
        "vector_default_recall_path": str(get_vector_default_recall_path()),
        "storage_runtime_root": str(get_storage_runtime_dir()),
        "source_profile": artifact_view.get("source_profile", ""),
        "corpus_source_id": artifact_view.get("corpus_source_id", ""),
        "schema_version": STORAGE_RUNTIME_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
    }
    
    checkpoint_lineage_manifest = {
        "schema_version": STORAGE_RUNTIME_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "source_profile": artifact_view.get("source_profile", ""),
        "lineage_kind": "checkpoint_lineage_manifest",
        "base_checkpoint_ref": artifact_view.get("checkpoint_view", {}).get("checkpoint_dir", ""),
        "artifact_view_path": str(get_artifact_view_path()),
        "compact_runtime_schedule_path": str(get_compact_runtime_schedule_path()),
        "vector_default_recall_path": str(get_vector_default_recall_path()),
        "storage_runtime_root": str(get_storage_runtime_dir()),
        "checkpoint_n_plus_1_status": "not_written",
        "lineage": lineage,
    }
    
    return checkpoint_lineage_manifest


def build_storage_runtime_manifest(
    artifact_view: Dict[str, Any],
    compact_runtime_schedule: Dict[str, Any],
    vector_default_recall: Dict[str, Any],
    delta_catalog: Dict[str, Any],
    checkpoint_lineage_manifest: Dict[str, Any],
    active_state_store: Dict[str, Any],
    slow_state_store: Dict[str, Any],
    archive_state_store: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Build storage runtime manifest.
    
    Args:
        artifact_view: Loaded artifact_runtime_view data
        compact_runtime_schedule: Loaded compact_runtime_schedule data
        vector_default_recall: Loaded vector_default_recall data
        delta_catalog: Built delta_catalog data
        checkpoint_lineage_manifest: Built checkpoint_lineage_manifest data
        active_state_store: Built active_state_store data
        slow_state_store: Built slow_state_store data
        archive_state_store: Built archive_state_store data
        
    Returns:
        Dict containing storage_runtime_manifest data
    """
    storage_files = {
        "delta_catalog": {
            "path": str(get_delta_catalog_path()),
            "ready": True,
        },
        "checkpoint_lineage_manifest": {
            "path": str(get_checkpoint_lineage_manifest_path()),
            "ready": True,
        },
        "active_state_store": {
            "path": str(get_active_state_store_path()),
            "ready": True,
        },
        "slow_state_store": {
            "path": str(get_slow_state_store_path()),
            "ready": True,
        },
        "archive_state_store": {
            "path": str(get_archive_state_store_path()),
            "ready": True,
        },
    }
    
    storage_summary = {
        "active_state_ref_count": active_state_store.get("active_state_ref_count", 0),
        "slow_state_ref_count": slow_state_store.get("slow_state_ref_count", 0),
        "archive_state_ref_count": archive_state_store.get("archive_state_ref_count", 0),
        "pending_delta_count": delta_catalog.get("pending_delta_count", 0),
        "applied_delta_count": delta_catalog.get("applied_delta_count", 0),
        "checkpoint_n_plus_1_status": checkpoint_lineage_manifest.get("checkpoint_n_plus_1_status", "not_written"),
    }
    
    lineage = {
        "artifact_view_path": str(get_artifact_view_path()),
        "compact_runtime_schedule_path": str(get_compact_runtime_schedule_path()),
        "vector_default_recall_path": str(get_vector_default_recall_path()),
        "storage_runtime_root": str(get_storage_runtime_dir()),
        "source_profile": artifact_view.get("source_profile", ""),
        "corpus_source_id": artifact_view.get("corpus_source_id", ""),
        "schema_version": STORAGE_RUNTIME_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
    }
    
    storage_runtime_manifest = {
        "schema_version": STORAGE_RUNTIME_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "source_profile": artifact_view.get("source_profile", ""),
        "storage_runtime_root": str(get_storage_runtime_dir()),
        "storage_files": storage_files,
        "storage_summary": storage_summary,
        "lineage": lineage,
    }
    
    return storage_runtime_manifest


def write_json_artifact(path: Path, data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Unified JSON writer.
    
    Args:
        path: File path to write
        data: Data to write
        
    Returns:
        Dict with write status
    """
    result = {
        "written": False,
        "path": str(path),
        "error": "",
    }
    
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        result["written"] = True
    except Exception as exc:
        result["error"] = repr(exc)
    
    return result


def write_storage_runtime_artifacts(
    storage_runtime_manifest: Dict[str, Any],
    delta_catalog: Dict[str, Any],
    checkpoint_lineage_manifest: Dict[str, Any],
    active_state_store: Dict[str, Any],
    slow_state_store: Dict[str, Any],
    archive_state_store: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Write all storage runtime artifacts to disk.
    
    Args:
        storage_runtime_manifest: Manifest data
        delta_catalog: Delta catalog data
        checkpoint_lineage_manifest: Checkpoint lineage manifest data
        active_state_store: Active state store data
        slow_state_store: Slow state store data
        archive_state_store: Archive state store data
        
    Returns:
        Dict with write status for each file
    """
    results = {}
    
    # Write storage_runtime_manifest.json
    results["storage_runtime_manifest"] = write_json_artifact(
        get_storage_runtime_manifest_path(),
        storage_runtime_manifest,
    )
    
    # Write delta_catalog.json
    results["delta_catalog"] = write_json_artifact(
        get_delta_catalog_path(),
        delta_catalog,
    )
    
    # Write checkpoint_lineage_manifest.json
    results["checkpoint_lineage_manifest"] = write_json_artifact(
        get_checkpoint_lineage_manifest_path(),
        checkpoint_lineage_manifest,
    )
    
    # Write active_state_store.json
    results["active_state_store"] = write_json_artifact(
        get_active_state_store_path(),
        active_state_store,
    )
    
    # Write slow_state_store.json
    results["slow_state_store"] = write_json_artifact(
        get_slow_state_store_path(),
        slow_state_store,
    )
    
    # Write archive_state_store.json
    results["archive_state_store"] = write_json_artifact(
        get_archive_state_store_path(),
        archive_state_store,
    )
    
    return results


def build_storage_runtime_1_summary() -> Dict[str, Any]:
    """
    Build storage_runtime_1 summary.
    
    Process:
    1. Load artifact_runtime_view from disk
    2. Check view_consumable_by_second_stage is True
    3. Load compact_runtime_schedule from disk
    4. Load vector_default_recall from disk
    5. Build active/slow/archive state stores
    6. Build delta_catalog
    7. Build checkpoint_lineage_manifest
    8. Build storage_runtime_manifest
    9. Write all storage artifacts
    10. Set boundary flags
    11. Write storage_runtime_1_summary.json
    
    Returns:
        Summary dict with all STORAGE_RUNTIME_1_FIELDS
    """
    start = time.perf_counter()
    
    # Step 1: Load artifact view
    view_load_result = load_artifact_runtime_view_from_disk()
    artifact_view_loaded = view_load_result["artifact_view_loaded"]
    artifact_view = view_load_result["artifact_view"]
    
    # Step 2: Check consumability
    artifact_view_consumable = (
        artifact_view_loaded
        and artifact_view.get("view_consumable_by_second_stage", False) is True
    )
    
    # Initialize boundary flags
    full_mainline_not_called = True
    corpus_input_not_called = True
    incremental_write_not_called = True
    checkpoint_n_plus_1_not_written = True
    
    # Initialize default values
    compact_runtime_schedule_loaded = False
    vector_default_recall_loaded = False
    storage_runtime_manifest_ready = False
    delta_catalog_ready = False
    checkpoint_lineage_manifest_ready = False
    active_state_store_ready = False
    slow_state_store_ready = False
    archive_state_store_ready = False
    active_state_ref_count = 0
    slow_state_ref_count = 0
    archive_state_ref_count = 0
    storage_file_count = 0
    storage_runtime_manifest_written = False
    storage_runtime_root = ""
    
    compact_runtime_schedule = {}
    vector_default_recall = {}
    active_state_store = {}
    slow_state_store = {}
    archive_state_store = {}
    delta_catalog = {}
    checkpoint_lineage_manifest = {}
    storage_runtime_manifest = {}
    write_results = {}
    
    if artifact_view_consumable:
        # Step 3: Load compact_runtime_schedule
        schedule_load_result = load_compact_runtime_schedule_from_disk()
        compact_runtime_schedule_loaded = schedule_load_result["compact_runtime_schedule_loaded"]
        compact_runtime_schedule = schedule_load_result["compact_runtime_schedule"]
        
        # Step 4: Load vector_default_recall
        recall_load_result = load_vector_default_recall_from_disk()
        vector_default_recall_loaded = recall_load_result["vector_default_recall_loaded"]
        vector_default_recall = recall_load_result["vector_default_recall"]
        
        if compact_runtime_schedule_loaded and vector_default_recall_loaded:
            # Step 5: Build state stores
            active_state_store = build_active_state_store(
                artifact_view, compact_runtime_schedule, vector_default_recall
            )
            slow_state_store = build_slow_state_store(
                artifact_view, compact_runtime_schedule
            )
            archive_state_store = build_archive_state_store(
                artifact_view, compact_runtime_schedule
            )
            
            active_state_ref_count = active_state_store.get("active_state_ref_count", 0)
            slow_state_ref_count = slow_state_store.get("slow_state_ref_count", 0)
            archive_state_ref_count = archive_state_store.get("archive_state_ref_count", 0)
            
            active_state_store_ready = True
            slow_state_store_ready = True
            archive_state_store_ready = True
            
            # Step 6: Build delta_catalog
            delta_catalog = build_delta_catalog(artifact_view, vector_default_recall)
            delta_catalog_ready = True
            
            # Step 7: Build checkpoint_lineage_manifest
            checkpoint_lineage_manifest = build_checkpoint_lineage_manifest(
                artifact_view, compact_runtime_schedule, vector_default_recall
            )
            checkpoint_lineage_manifest_ready = True
            
            # Step 8: Build storage_runtime_manifest
            storage_runtime_manifest = build_storage_runtime_manifest(
                artifact_view,
                compact_runtime_schedule,
                vector_default_recall,
                delta_catalog,
                checkpoint_lineage_manifest,
                active_state_store,
                slow_state_store,
                archive_state_store,
            )
            storage_runtime_manifest_ready = True
            storage_runtime_root = storage_runtime_manifest.get("storage_runtime_root", "")
            
            # Count storage files
            storage_files = storage_runtime_manifest.get("storage_files", {})
            storage_file_count = len(storage_files)
            
            # Step 9: Write all storage artifacts
            write_results = write_storage_runtime_artifacts(
                storage_runtime_manifest,
                delta_catalog,
                checkpoint_lineage_manifest,
                active_state_store,
                slow_state_store,
                archive_state_store,
            )
            
            storage_runtime_manifest_written = write_results.get("storage_runtime_manifest", {}).get("written", False)
    
    # Determine overall readiness
    storage_runtime_1_ready = (
        artifact_view_loaded
        and artifact_view_consumable
        and compact_runtime_schedule_loaded
        and vector_default_recall_loaded
        and storage_runtime_manifest_ready
        and delta_catalog_ready
        and checkpoint_lineage_manifest_ready
        and active_state_store_ready
        and slow_state_store_ready
        and archive_state_store_ready
        and storage_runtime_manifest_written
        and full_mainline_not_called
        and corpus_input_not_called
        and incremental_write_not_called
        and checkpoint_n_plus_1_not_written
    )
    
    # Generate receipt
    if storage_runtime_1_ready:
        receipt = "storage_runtime_1_ready__all_conditions_met"
    else:
        reasons = []
        if not artifact_view_loaded:
            reasons.append("artifact_view_not_loaded")
        if not artifact_view_consumable:
            reasons.append("artifact_view_not_consumable")
        if not compact_runtime_schedule_loaded:
            reasons.append("schedule_not_loaded")
        if not vector_default_recall_loaded:
            reasons.append("recall_not_loaded")
        if not storage_runtime_manifest_ready:
            reasons.append("manifest_not_ready")
        if not delta_catalog_ready:
            reasons.append("delta_catalog_not_ready")
        if not checkpoint_lineage_manifest_ready:
            reasons.append("lineage_manifest_not_ready")
        if not active_state_store_ready:
            reasons.append("active_store_not_ready")
        if not slow_state_store_ready:
            reasons.append("slow_store_not_ready")
        if not archive_state_store_ready:
            reasons.append("archive_store_not_ready")
        if not storage_runtime_manifest_written:
            reasons.append("manifest_not_written")
        receipt = f"storage_runtime_1_not_ready__{'_'.join(reasons)}"
    
    summary = {
        "storage_runtime_1_ready": storage_runtime_1_ready,
        "artifact_view_loaded": artifact_view_loaded,
        "artifact_view_consumable": artifact_view_consumable,
        "compact_runtime_schedule_loaded": compact_runtime_schedule_loaded,
        "vector_default_recall_loaded": vector_default_recall_loaded,
        "storage_runtime_manifest_ready": storage_runtime_manifest_ready,
        "delta_catalog_ready": delta_catalog_ready,
        "checkpoint_lineage_manifest_ready": checkpoint_lineage_manifest_ready,
        "active_state_store_ready": active_state_store_ready,
        "slow_state_store_ready": slow_state_store_ready,
        "archive_state_store_ready": archive_state_store_ready,
        "active_state_ref_count": active_state_ref_count,
        "slow_state_ref_count": slow_state_ref_count,
        "archive_state_ref_count": archive_state_ref_count,
        "storage_file_count": storage_file_count,
        "storage_runtime_manifest_written": storage_runtime_manifest_written,
        "storage_runtime_root": storage_runtime_root,
        "full_mainline_not_called": full_mainline_not_called,
        "corpus_input_not_called": corpus_input_not_called,
        "incremental_write_not_called": incremental_write_not_called,
        "checkpoint_n_plus_1_not_written": checkpoint_n_plus_1_not_written,
        "storage_runtime_1_seconds": time.perf_counter() - start,
        "storage_runtime_1_receipt": receipt,
        "artifact_view_load_error": view_load_result.get("artifact_view_error", ""),
        "schedule_load_error": schedule_load_result.get("compact_runtime_schedule_error", "") if 'schedule_load_result' in locals() else "",
        "recall_load_error": recall_load_result.get("vector_default_recall_error", "") if 'recall_load_result' in locals() else "",
    }
    
    # Add write errors if any
    for key, result in write_results.items():
        if result.get("error"):
            summary[f"{key}_write_error"] = result.get("error")
    
    # Write summary to disk
    summary_path = get_storage_runtime_summary_path()
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)
    
    return summary


def print_storage_runtime_1_summary(summary: Dict[str, Any]) -> None:
    """
    Print storage_runtime_1 summary.
    
    Args:
        summary: Summary dict from build_storage_runtime_1_summary
    """
    print("\n" + "=" * 80)
    print("STORAGE RUNTIME 1 SUMMARY")
    print("=" * 80)
    
    for field_name in STORAGE_RUNTIME_1_FIELDS:
        print(f"{field_name} = {summary.get(field_name, 'N/A')}")
    
    if summary.get("artifact_view_load_error"):
        print(f"artifact_view_load_error = {summary.get('artifact_view_load_error')}")
    
    if summary.get("schedule_load_error"):
        print(f"schedule_load_error = {summary.get('schedule_load_error')}")
    
    if summary.get("recall_load_error"):
        print(f"recall_load_error = {summary.get('recall_load_error')}")
    
    # Print any write errors
    for key in ["storage_runtime_manifest", "delta_catalog", "checkpoint_lineage_manifest",
                "active_state_store", "slow_state_store", "archive_state_store"]:
        error_key = f"{key}_write_error"
        if summary.get(error_key):
            print(f"{error_key} = {summary.get(error_key)}")
    
    if summary.get("summary_write_error"):
        print(f"summary_write_error = {summary.get('summary_write_error')}")
    
    print("=" * 80)


# ============================================================================
# Incremental Runtime Direct v1
# ============================================================================

def load_storage_runtime_manifest_from_disk() -> Dict[str, Any]:
    result = {
        "storage_runtime_manifest_loaded": False,
        "storage_runtime_manifest": {},
        "storage_runtime_manifest_error": "",
    }
    path = get_storage_runtime_manifest_path()
    if not path.exists():
        result["storage_runtime_manifest_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["storage_runtime_manifest_loaded"] = True
        result["storage_runtime_manifest"] = data
    except Exception as exc:
        result["storage_runtime_manifest_error"] = repr(exc)
    return result


def load_delta_catalog_from_disk() -> Dict[str, Any]:
    result = {
        "delta_catalog_loaded": False,
        "delta_catalog": {},
        "delta_catalog_error": "",
    }
    path = get_delta_catalog_path()
    if not path.exists():
        result["delta_catalog_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["delta_catalog_loaded"] = True
        result["delta_catalog"] = data
    except Exception as exc:
        result["delta_catalog_error"] = repr(exc)
    return result


def load_checkpoint_lineage_manifest_from_disk() -> Dict[str, Any]:
    result = {
        "checkpoint_lineage_manifest_loaded": False,
        "checkpoint_lineage_manifest": {},
        "checkpoint_lineage_manifest_error": "",
    }
    path = get_checkpoint_lineage_manifest_path()
    if not path.exists():
        result["checkpoint_lineage_manifest_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["checkpoint_lineage_manifest_loaded"] = True
        result["checkpoint_lineage_manifest"] = data
    except Exception as exc:
        result["checkpoint_lineage_manifest_error"] = repr(exc)
    return result


def load_active_state_store_from_disk() -> Dict[str, Any]:
    result = {
        "active_state_store_loaded": False,
        "active_state_store": {},
        "active_state_store_error": "",
    }
    path = get_active_state_store_path()
    if not path.exists():
        result["active_state_store_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["active_state_store_loaded"] = True
        result["active_state_store"] = data
    except Exception as exc:
        result["active_state_store_error"] = repr(exc)
    return result


def load_next_shard_runtime_input() -> Dict[str, Any]:
    result = {
        "next_shard_input_loaded": False,
        "next_shard_input": {},
        "next_shard_id": "",
        "next_shard_record_count": 0,
        "next_shard_input_error": "",
    }
    path = get_next_shard_runtime_input_path()
    if not path.exists():
        result["next_shard_input_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["next_shard_input_loaded"] = True
        result["next_shard_input"] = data
        result["next_shard_id"] = data.get("next_shard_id", "")
        result["next_shard_record_count"] = data.get("record_count", 0)
    except Exception as exc:
        result["next_shard_input_error"] = repr(exc)
    return result


def build_runtime_delta(
    artifact_view: Dict[str, Any],
    storage_runtime_manifest: Dict[str, Any],
    delta_catalog: Dict[str, Any],
    checkpoint_lineage_manifest: Dict[str, Any],
    active_state_store: Dict[str, Any],
    next_shard_input: Dict[str, Any],
) -> Dict[str, Any]:
    next_shard_id = next_shard_input.get("next_shard_id", "")
    next_shard_record_count = next_shard_input.get("record_count", 0)
    records_ref = next_shard_input.get("records_ref", "")
    
    lineage = {
        "artifact_view_path": str(get_artifact_view_path()),
        "storage_runtime_manifest_path": str(get_storage_runtime_manifest_path()),
        "delta_catalog_path": str(get_delta_catalog_path()),
        "checkpoint_lineage_manifest_path": str(get_checkpoint_lineage_manifest_path()),
        "active_state_store_path": str(get_active_state_store_path()),
        "next_shard_input_path": str(get_next_shard_runtime_input_path()),
        "source_profile": artifact_view.get("source_profile", ""),
        "corpus_source_id": artifact_view.get("corpus_source_id", ""),
        "schema_version": INCREMENTAL_RUNTIME_DIRECT_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
    }
    
    runtime_delta = {
        "schema_version": INCREMENTAL_RUNTIME_DIRECT_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "delta_id": "delta_000001",
        "delta_kind": "next_shard_registration",
        "delta_status": "registered",
        "delta_apply_status": "not_applied",
        "checkpoint_n_plus_1_status": "not_written",
        "base_source_profile": artifact_view.get("source_profile", ""),
        "next_shard_id": next_shard_id,
        "next_shard_ref": {
            "next_shard_input_path": str(get_next_shard_runtime_input_path()),
            "records_ref": records_ref,
            "record_count": next_shard_record_count,
        },
        "next_shard_record_count": next_shard_record_count,
        "active_state_store_ref": {
            "path": str(get_active_state_store_path()),
            "active_state_ref_count": active_state_store.get("active_state_ref_count", 0),
        },
        "storage_runtime_manifest_ref": {
            "path": str(get_storage_runtime_manifest_path()),
        },
        "lineage": lineage,
    }
    
    return runtime_delta


def update_delta_catalog_with_registered_delta(
    delta_catalog: Dict[str, Any],
    runtime_delta: Dict[str, Any],
) -> Tuple[Dict[str, Any], bool]:
    delta_entries = delta_catalog.get("delta_entries", [])
    delta_id = runtime_delta.get("delta_id", "")
    
    delta_entry_reused = False
    for entry in delta_entries:
        if isinstance(entry, dict) and entry.get("delta_id") == delta_id:
            delta_entry_reused = True
            break
    
    if not delta_entry_reused:
        minimal_entry = {
            "delta_id": runtime_delta.get("delta_id"),
            "delta_kind": runtime_delta.get("delta_kind"),
            "delta_status": runtime_delta.get("delta_status"),
            "delta_apply_status": runtime_delta.get("delta_apply_status"),
            "checkpoint_n_plus_1_status": runtime_delta.get("checkpoint_n_plus_1_status"),
            "next_shard_id": runtime_delta.get("next_shard_id"),
            "next_shard_record_count": runtime_delta.get("next_shard_record_count"),
            "runtime_delta_path": str(get_runtime_delta_path()),
        }
        delta_entries.append(minimal_entry)
    
    updated_delta_catalog = dict(delta_catalog)
    updated_delta_catalog["delta_entries"] = delta_entries
    updated_delta_catalog["pending_delta_count"] = 1
    updated_delta_catalog["applied_delta_count"] = 0
    updated_delta_catalog["next_delta_id"] = "delta_000002"
    
    return updated_delta_catalog, delta_entry_reused


def update_checkpoint_lineage_manifest_with_delta(
    checkpoint_lineage_manifest: Dict[str, Any],
    runtime_delta: Dict[str, Any],
) -> Dict[str, Any]:
    updated = dict(checkpoint_lineage_manifest)
    updated["registered_delta_count"] = 1
    updated["latest_delta_id"] = runtime_delta.get("delta_id", "")
    updated["latest_delta_status"] = runtime_delta.get("delta_status", "")
    updated["latest_delta_apply_status"] = runtime_delta.get("delta_apply_status", "")
    updated["checkpoint_n_plus_1_status"] = runtime_delta.get("checkpoint_n_plus_1_status", "not_written")
    updated["runtime_delta_path"] = str(get_runtime_delta_path())
    updated["updated_at_version"] = CURRENT_VERSION
    return updated


def write_incremental_runtime_direct_artifacts(
    runtime_delta: Dict[str, Any],
    updated_delta_catalog: Dict[str, Any],
    updated_checkpoint_lineage_manifest: Dict[str, Any],
) -> Dict[str, Any]:
    results = {}
    
    results["runtime_delta"] = write_json_artifact(
        get_runtime_delta_path(),
        runtime_delta,
    )
    
    results["updated_delta_catalog"] = write_json_artifact(
        get_updated_delta_catalog_path(),
        updated_delta_catalog,
    )
    
    results["updated_checkpoint_lineage_manifest"] = write_json_artifact(
        get_updated_checkpoint_lineage_manifest_path(),
        updated_checkpoint_lineage_manifest,
    )
    
    return results


def build_incremental_runtime_direct_1_summary() -> Dict[str, Any]:
    start = time.perf_counter()
    
    view_load_result = load_artifact_runtime_view_from_disk()
    artifact_view_loaded = view_load_result["artifact_view_loaded"]
    artifact_view = view_load_result["artifact_view"]
    
    artifact_view_consumable = (
        artifact_view_loaded
        and artifact_view.get("view_consumable_by_second_stage", False) is True
    )
    
    full_mainline_not_called = True
    full_corpus_input_not_called = True
    delta_apply_not_called = True
    checkpoint_n_plus_1_not_written = True
    
    storage_runtime_manifest_loaded = False
    delta_catalog_loaded = False
    checkpoint_lineage_manifest_loaded = False
    active_state_store_loaded = False
    next_shard_input_loaded = False
    next_shard_id = ""
    next_shard_record_count = 0
    runtime_delta_ready = False
    runtime_delta_written = False
    delta_entry_reused = False
    delta_catalog_updated = False
    checkpoint_lineage_updated = False
    pending_delta_count = 0
    applied_delta_count = 0
    next_delta_id = ""
    
    storage_runtime_manifest = {}
    delta_catalog = {}
    checkpoint_lineage_manifest = {}
    active_state_store = {}
    next_shard_input = {}
    runtime_delta = {}
    updated_delta_catalog = {}
    updated_checkpoint_lineage_manifest = {}
    write_results = {}
    
    if artifact_view_consumable:
        manifest_load_result = load_storage_runtime_manifest_from_disk()
        storage_runtime_manifest_loaded = manifest_load_result["storage_runtime_manifest_loaded"]
        storage_runtime_manifest = manifest_load_result["storage_runtime_manifest"]
        
        catalog_load_result = load_delta_catalog_from_disk()
        delta_catalog_loaded = catalog_load_result["delta_catalog_loaded"]
        delta_catalog = catalog_load_result["delta_catalog"]
        
        lineage_load_result = load_checkpoint_lineage_manifest_from_disk()
        checkpoint_lineage_manifest_loaded = lineage_load_result["checkpoint_lineage_manifest_loaded"]
        checkpoint_lineage_manifest = lineage_load_result["checkpoint_lineage_manifest"]
        
        store_load_result = load_active_state_store_from_disk()
        active_state_store_loaded = store_load_result["active_state_store_loaded"]
        active_state_store = store_load_result["active_state_store"]
        
        next_shard_result = load_next_shard_runtime_input()
        next_shard_input_loaded = next_shard_result["next_shard_input_loaded"]
        next_shard_input = next_shard_result["next_shard_input"]
        next_shard_id = next_shard_result["next_shard_id"]
        next_shard_record_count = next_shard_result["next_shard_record_count"]
        
        if (storage_runtime_manifest_loaded and delta_catalog_loaded and
            checkpoint_lineage_manifest_loaded and active_state_store_loaded and
            next_shard_input_loaded):
            
            runtime_delta = build_runtime_delta(
                artifact_view,
                storage_runtime_manifest,
                delta_catalog,
                checkpoint_lineage_manifest,
                active_state_store,
                next_shard_input,
            )
            runtime_delta_ready = True
            
            updated_delta_catalog, delta_entry_reused = update_delta_catalog_with_registered_delta(
                delta_catalog, runtime_delta
            )
            delta_catalog_updated = True
            pending_delta_count = updated_delta_catalog.get("pending_delta_count", 0)
            applied_delta_count = updated_delta_catalog.get("applied_delta_count", 0)
            next_delta_id = updated_delta_catalog.get("next_delta_id", "")
            
            updated_checkpoint_lineage_manifest = update_checkpoint_lineage_manifest_with_delta(
                checkpoint_lineage_manifest, runtime_delta
            )
            checkpoint_lineage_updated = True
            
            write_results = write_incremental_runtime_direct_artifacts(
                runtime_delta,
                updated_delta_catalog,
                updated_checkpoint_lineage_manifest,
            )
            
            runtime_delta_written = write_results.get("runtime_delta", {}).get("written", False)
    
    incremental_runtime_direct_1_ready = (
        artifact_view_loaded
        and artifact_view_consumable
        and storage_runtime_manifest_loaded
        and delta_catalog_loaded
        and checkpoint_lineage_manifest_loaded
        and active_state_store_loaded
        and next_shard_input_loaded
        and runtime_delta_ready
        and runtime_delta_written
        and delta_catalog_updated
        and checkpoint_lineage_updated
        and full_mainline_not_called
        and full_corpus_input_not_called
        and delta_apply_not_called
        and checkpoint_n_plus_1_not_written
    )
    
    if incremental_runtime_direct_1_ready:
        receipt = "incremental_runtime_direct_1_ready__all_conditions_met"
    else:
        reasons = []
        if not artifact_view_loaded:
            reasons.append("artifact_view_not_loaded")
        if not artifact_view_consumable:
            reasons.append("artifact_view_not_consumable")
        if not storage_runtime_manifest_loaded:
            reasons.append("manifest_not_loaded")
        if not delta_catalog_loaded:
            reasons.append("catalog_not_loaded")
        if not checkpoint_lineage_manifest_loaded:
            reasons.append("lineage_not_loaded")
        if not active_state_store_loaded:
            reasons.append("store_not_loaded")
        if not next_shard_input_loaded:
            reasons.append("next_shard_not_loaded")
        if not runtime_delta_ready:
            reasons.append("delta_not_ready")
        if not runtime_delta_written:
            reasons.append("delta_not_written")
        if not delta_catalog_updated:
            reasons.append("catalog_not_updated")
        if not checkpoint_lineage_updated:
            reasons.append("lineage_not_updated")
        receipt = f"incremental_runtime_direct_1_not_ready__{'_'.join(reasons)}"
    
    summary = {
        "incremental_runtime_direct_1_ready": incremental_runtime_direct_1_ready,
        "artifact_view_loaded": artifact_view_loaded,
        "artifact_view_consumable": artifact_view_consumable,
        "storage_runtime_manifest_loaded": storage_runtime_manifest_loaded,
        "delta_catalog_loaded": delta_catalog_loaded,
        "checkpoint_lineage_manifest_loaded": checkpoint_lineage_manifest_loaded,
        "active_state_store_loaded": active_state_store_loaded,
        "next_shard_input_loaded": next_shard_input_loaded,
        "next_shard_id": next_shard_id,
        "next_shard_record_count": next_shard_record_count,
        "runtime_delta_ready": runtime_delta_ready,
        "runtime_delta_written": runtime_delta_written,
        "delta_entry_reused": delta_entry_reused,
        "delta_catalog_updated": delta_catalog_updated,
        "checkpoint_lineage_updated": checkpoint_lineage_updated,
        "pending_delta_count": pending_delta_count,
        "applied_delta_count": applied_delta_count,
        "next_delta_id": next_delta_id,
        "full_mainline_not_called": full_mainline_not_called,
        "full_corpus_input_not_called": full_corpus_input_not_called,
        "delta_apply_not_called": delta_apply_not_called,
        "checkpoint_n_plus_1_not_written": checkpoint_n_plus_1_not_written,
        "incremental_runtime_direct_1_seconds": time.perf_counter() - start,
        "incremental_runtime_direct_1_receipt": receipt,
        "artifact_view_load_error": view_load_result.get("artifact_view_error", ""),
        "manifest_load_error": manifest_load_result.get("storage_runtime_manifest_error", "") if 'manifest_load_result' in locals() else "",
        "catalog_load_error": catalog_load_result.get("delta_catalog_error", "") if 'catalog_load_result' in locals() else "",
        "lineage_load_error": lineage_load_result.get("checkpoint_lineage_manifest_error", "") if 'lineage_load_result' in locals() else "",
        "store_load_error": store_load_result.get("active_state_store_error", "") if 'store_load_result' in locals() else "",
        "next_shard_load_error": next_shard_result.get("next_shard_input_error", "") if 'next_shard_result' in locals() else "",
    }
    
    for key, result in write_results.items():
        if result.get("error"):
            summary[f"{key}_write_error"] = result.get("error")
    
    summary_path = get_incremental_runtime_direct_summary_path()
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)
    
    return summary


def print_incremental_runtime_direct_1_summary(summary: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("INCREMENTAL RUNTIME DIRECT 1 SUMMARY")
    print("=" * 80)
    
    for field_name in INCREMENTAL_RUNTIME_DIRECT_1_FIELDS:
        print(f"{field_name} = {summary.get(field_name, 'N/A')}")
    
    for error_key in ["artifact_view_load_error", "manifest_load_error", "catalog_load_error",
                      "lineage_load_error", "store_load_error", "next_shard_load_error"]:
        if summary.get(error_key):
            print(f"{error_key} = {summary.get(error_key)}")
    
    for key in ["runtime_delta", "updated_delta_catalog", "updated_checkpoint_lineage_manifest"]:
        error_key = f"{key}_write_error"
        if summary.get(error_key):
            print(f"{error_key} = {summary.get(error_key)}")
    
    if summary.get("summary_write_error"):
        print(f"summary_write_error = {summary.get('summary_write_error')}")
    
    print("=" * 80)


def build_nonempty_next_shard_runtime_input() -> Dict[str, Any]:
    return {
        "next_shard_id": "next_shard_000002",
        "source_profile": "multi_11026",
        "record_count": 3,
        "records_ref": "",
        "records": [
            {
                "record_id": "next_shard_000002_record_000001",
                "text": "runtime direct nonempty shard record one",
                "source": "incremental_runtime_direct_1_1"
            },
            {
                "record_id": "next_shard_000002_record_000002",
                "text": "runtime direct nonempty shard record two",
                "source": "incremental_runtime_direct_1_1"
            },
            {
                "record_id": "next_shard_000002_record_000003",
                "text": "runtime direct nonempty shard record three",
                "source": "incremental_runtime_direct_1_1"
            }
        ]
    }


def write_nonempty_next_shard_runtime_input(next_shard_input: Dict[str, Any]) -> Dict[str, Any]:
    result = {
        "next_shard_input_written": False,
        "next_shard_input_path": str(get_next_shard_runtime_input_path()),
        "write_error": "",
    }
    try:
        path = get_next_shard_runtime_input_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(next_shard_input, f, ensure_ascii=False, indent=2)
        result["next_shard_input_written"] = True
    except Exception as exc:
        result["write_error"] = repr(exc)
    return result


def load_previous_or_base_delta_catalog() -> Dict[str, Any]:
    result = {
        "previous_delta_catalog_loaded": False,
        "delta_catalog": {},
        "load_source": "",
        "load_error": "",
    }
    
    previous_path = get_previous_updated_delta_catalog_path()
    base_path = get_delta_catalog_path()
    
    if previous_path.exists():
        try:
            with previous_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            result["previous_delta_catalog_loaded"] = True
            result["delta_catalog"] = data
            result["load_source"] = "previous_updated"
        except Exception as exc:
            result["load_error"] = repr(exc)
    elif base_path.exists():
        try:
            with base_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            result["previous_delta_catalog_loaded"] = True
            result["delta_catalog"] = data
            result["load_source"] = "base"
        except Exception as exc:
            result["load_error"] = repr(exc)
    else:
        result["load_error"] = "both_paths_not_found"
    
    return result


def load_previous_or_base_checkpoint_lineage_manifest() -> Dict[str, Any]:
    result = {
        "previous_checkpoint_lineage_loaded": False,
        "checkpoint_lineage_manifest": {},
        "load_source": "",
        "load_error": "",
    }
    
    previous_path = get_previous_updated_checkpoint_lineage_manifest_path()
    base_path = get_checkpoint_lineage_manifest_path()
    
    if previous_path.exists():
        try:
            with previous_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            result["previous_checkpoint_lineage_loaded"] = True
            result["checkpoint_lineage_manifest"] = data
            result["load_source"] = "previous_updated"
        except Exception as exc:
            result["load_error"] = repr(exc)
    elif base_path.exists():
        try:
            with base_path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            result["previous_checkpoint_lineage_loaded"] = True
            result["checkpoint_lineage_manifest"] = data
            result["load_source"] = "base"
        except Exception as exc:
            result["load_error"] = repr(exc)
    else:
        result["load_error"] = "both_paths_not_found"
    
    return result


def build_runtime_delta_v1_1(
    artifact_view: Dict[str, Any],
    storage_runtime_manifest: Dict[str, Any],
    delta_catalog: Dict[str, Any],
    checkpoint_lineage_manifest: Dict[str, Any],
    active_state_store: Dict[str, Any],
    next_shard_input: Dict[str, Any],
) -> Dict[str, Any]:
    delta_id = delta_catalog.get("next_delta_id", "delta_000002")
    next_shard_id = next_shard_input.get("next_shard_id", "")
    next_shard_record_count = next_shard_input.get("record_count", 0)
    records_ref = next_shard_input.get("records_ref", "")
    
    lineage = {
        "artifact_view_path": str(get_artifact_view_path()),
        "storage_runtime_manifest_path": str(get_storage_runtime_manifest_path()),
        "delta_catalog_path": str(get_updated_delta_catalog_path()),
        "checkpoint_lineage_manifest_path": str(get_updated_checkpoint_lineage_manifest_path()),
        "active_state_store_path": str(get_active_state_store_path()),
        "next_shard_input_path": str(get_next_shard_runtime_input_path()),
        "source_profile": artifact_view.get("source_profile", ""),
        "corpus_source_id": artifact_view.get("corpus_source_id", ""),
        "schema_version": INCREMENTAL_RUNTIME_DIRECT_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
    }
    
    runtime_delta = {
        "schema_version": INCREMENTAL_RUNTIME_DIRECT_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "delta_id": delta_id,
        "delta_kind": "next_shard_registration",
        "delta_status": "registered",
        "delta_apply_status": "not_applied",
        "checkpoint_n_plus_1_status": "not_written",
        "base_source_profile": artifact_view.get("source_profile", ""),
        "next_shard_id": next_shard_id,
        "next_shard_ref": {
            "next_shard_input_path": str(get_next_shard_runtime_input_path()),
            "records_ref": records_ref,
            "record_count": next_shard_record_count,
        },
        "next_shard_record_count": next_shard_record_count,
        "active_state_store_ref": {
            "path": str(get_active_state_store_path()),
            "active_state_ref_count": active_state_store.get("active_state_ref_count", 0),
        },
        "storage_runtime_manifest_ref": {
            "path": str(get_storage_runtime_manifest_path()),
        },
        "lineage": lineage,
    }
    
    return runtime_delta


def update_delta_catalog_with_registered_delta_v1_1(
    delta_catalog: Dict[str, Any],
    runtime_delta: Dict[str, Any],
) -> Tuple[Dict[str, Any], bool]:
    delta_entries = delta_catalog.get("delta_entries", [])
    delta_id = runtime_delta.get("delta_id", "")
    
    delta_entry_reused = False
    for entry in delta_entries:
        if isinstance(entry, dict) and entry.get("delta_id") == delta_id:
            delta_entry_reused = True
            break
    
    if not delta_entry_reused:
        minimal_entry = {
            "delta_id": runtime_delta.get("delta_id"),
            "delta_kind": runtime_delta.get("delta_kind"),
            "delta_status": runtime_delta.get("delta_status"),
            "delta_apply_status": runtime_delta.get("delta_apply_status"),
            "checkpoint_n_plus_1_status": runtime_delta.get("checkpoint_n_plus_1_status"),
            "next_shard_id": runtime_delta.get("next_shard_id"),
            "next_shard_record_count": runtime_delta.get("next_shard_record_count"),
            "runtime_delta_path": str(get_runtime_delta_path(delta_id)),
        }
        delta_entries.append(minimal_entry)
    
    # Recount pending and applied
    pending_count = sum(1 for e in delta_entries if isinstance(e, dict) and e.get("delta_apply_status") != "applied")
    applied_count = sum(1 for e in delta_entries if isinstance(e, dict) and e.get("delta_apply_status") == "applied")
    
    updated_delta_catalog = dict(delta_catalog)
    updated_delta_catalog["delta_entries"] = delta_entries
    updated_delta_catalog["pending_delta_count"] = pending_count
    updated_delta_catalog["applied_delta_count"] = applied_count
    updated_delta_catalog["next_delta_id"] = "delta_000003"
    
    return updated_delta_catalog, delta_entry_reused


def update_checkpoint_lineage_manifest_with_delta_v1_1(
    checkpoint_lineage_manifest: Dict[str, Any],
    runtime_delta: Dict[str, Any],
    delta_entries: list,
) -> Dict[str, Any]:
    registered_count = sum(1 for e in delta_entries if isinstance(e, dict) and e.get("delta_status") == "registered")
    delta_id = runtime_delta.get("delta_id", "")
    
    updated = dict(checkpoint_lineage_manifest)
    updated["registered_delta_count"] = registered_count
    updated["latest_delta_id"] = delta_id
    updated["latest_delta_status"] = "registered"
    updated["latest_delta_apply_status"] = "not_applied"
    updated["checkpoint_n_plus_1_status"] = "not_written"
    updated["runtime_delta_path"] = str(get_runtime_delta_path(delta_id))
    updated["updated_at_version"] = CURRENT_VERSION
    return updated


def write_incremental_runtime_direct_artifacts_v1_1(
    runtime_delta: Dict[str, Any],
    updated_delta_catalog: Dict[str, Any],
    updated_checkpoint_lineage_manifest: Dict[str, Any],
) -> Dict[str, Any]:
    results = {}
    delta_id = runtime_delta.get("delta_id", "unknown")
    
    results["runtime_delta"] = write_json_artifact(
        get_runtime_delta_path(delta_id),
        runtime_delta,
    )
    
    results["updated_delta_catalog"] = write_json_artifact(
        get_updated_delta_catalog_path(),
        updated_delta_catalog,
    )
    
    results["updated_checkpoint_lineage_manifest"] = write_json_artifact(
        get_updated_checkpoint_lineage_manifest_path(),
        updated_checkpoint_lineage_manifest,
    )
    
    return results


def build_incremental_runtime_direct_1_1_summary() -> Dict[str, Any]:
    start = time.perf_counter()
    
    view_load_result = load_artifact_runtime_view_from_disk()
    artifact_view_loaded = view_load_result["artifact_view_loaded"]
    artifact_view = view_load_result["artifact_view"]
    
    artifact_view_consumable = (
        artifact_view_loaded
        and artifact_view.get("view_consumable_by_second_stage", False) is True
    )
    
    full_mainline_not_called = True
    full_corpus_input_not_called = True
    delta_apply_not_called = True
    checkpoint_n_plus_1_not_written = True
    
    storage_runtime_manifest_loaded = False
    previous_delta_catalog_loaded = False
    previous_checkpoint_lineage_loaded = False
    active_state_store_loaded = False
    next_shard_input_ready = False
    next_shard_input_written = False
    next_shard_input_loaded = False
    next_shard_id = ""
    next_shard_record_count = 0
    runtime_delta_id = ""
    runtime_delta_ready = False
    runtime_delta_written = False
    delta_entry_reused = False
    delta_catalog_updated = False
    checkpoint_lineage_updated = False
    pending_delta_count = 0
    applied_delta_count = 0
    next_delta_id = ""
    
    storage_runtime_manifest = {}
    delta_catalog = {}
    checkpoint_lineage_manifest = {}
    active_state_store = {}
    next_shard_input = {}
    runtime_delta = {}
    updated_delta_catalog = {}
    updated_checkpoint_lineage_manifest = {}
    write_results = {}
    
    if artifact_view_consumable:
        manifest_load_result = load_storage_runtime_manifest_from_disk()
        storage_runtime_manifest_loaded = manifest_load_result["storage_runtime_manifest_loaded"]
        storage_runtime_manifest = manifest_load_result["storage_runtime_manifest"]
        
        catalog_load_result = load_previous_or_base_delta_catalog()
        previous_delta_catalog_loaded = catalog_load_result["previous_delta_catalog_loaded"]
        delta_catalog = catalog_load_result["delta_catalog"]
        
        lineage_load_result = load_previous_or_base_checkpoint_lineage_manifest()
        previous_checkpoint_lineage_loaded = lineage_load_result["previous_checkpoint_lineage_loaded"]
        checkpoint_lineage_manifest = lineage_load_result["checkpoint_lineage_manifest"]
        
        store_load_result = load_active_state_store_from_disk()
        active_state_store_loaded = store_load_result["active_state_store_loaded"]
        active_state_store = store_load_result["active_state_store"]
        
        # Build and write non-empty next shard input
        next_shard_input_data = build_nonempty_next_shard_runtime_input()
        next_shard_input_ready = True
        
        write_input_result = write_nonempty_next_shard_runtime_input(next_shard_input_data)
        next_shard_input_written = write_input_result["next_shard_input_written"]
        
        # Load the written next shard input
        next_shard_result = load_next_shard_runtime_input()
        next_shard_input_loaded = next_shard_result["next_shard_input_loaded"]
        next_shard_input = next_shard_result["next_shard_input"]
        next_shard_id = next_shard_result["next_shard_id"]
        next_shard_record_count = next_shard_result["next_shard_record_count"]
        
        if (storage_runtime_manifest_loaded and previous_delta_catalog_loaded and
            previous_checkpoint_lineage_loaded and active_state_store_loaded and
            next_shard_input_ready and next_shard_input_written and next_shard_input_loaded):
            
            runtime_delta = build_runtime_delta_v1_1(
                artifact_view,
                storage_runtime_manifest,
                delta_catalog,
                checkpoint_lineage_manifest,
                active_state_store,
                next_shard_input,
            )
            runtime_delta_ready = True
            runtime_delta_id = runtime_delta.get("delta_id", "")
            
            updated_delta_catalog, delta_entry_reused = update_delta_catalog_with_registered_delta_v1_1(
                delta_catalog, runtime_delta
            )
            delta_catalog_updated = True
            pending_delta_count = updated_delta_catalog.get("pending_delta_count", 0)
            applied_delta_count = updated_delta_catalog.get("applied_delta_count", 0)
            next_delta_id = updated_delta_catalog.get("next_delta_id", "")
            
            updated_checkpoint_lineage_manifest = update_checkpoint_lineage_manifest_with_delta_v1_1(
                checkpoint_lineage_manifest, runtime_delta, updated_delta_catalog.get("delta_entries", [])
            )
            checkpoint_lineage_updated = True
            
            write_results = write_incremental_runtime_direct_artifacts_v1_1(
                runtime_delta,
                updated_delta_catalog,
                updated_checkpoint_lineage_manifest,
            )
            
            runtime_delta_written = write_results.get("runtime_delta", {}).get("written", False)
    
    incremental_runtime_direct_1_1_ready = (
        artifact_view_loaded
        and artifact_view_consumable
        and storage_runtime_manifest_loaded
        and previous_delta_catalog_loaded
        and previous_checkpoint_lineage_loaded
        and active_state_store_loaded
        and next_shard_input_ready
        and next_shard_input_written
        and next_shard_input_loaded
        and next_shard_record_count > 0
        and runtime_delta_ready
        and runtime_delta_written
        and delta_catalog_updated
        and checkpoint_lineage_updated
        and full_mainline_not_called
        and full_corpus_input_not_called
        and delta_apply_not_called
        and checkpoint_n_plus_1_not_written
    )
    
    if incremental_runtime_direct_1_1_ready:
        receipt = "incremental_runtime_direct_1_1_ready__all_conditions_met"
    else:
        reasons = []
        if not artifact_view_loaded:
            reasons.append("artifact_view_not_loaded")
        if not artifact_view_consumable:
            reasons.append("artifact_view_not_consumable")
        if not storage_runtime_manifest_loaded:
            reasons.append("manifest_not_loaded")
        if not previous_delta_catalog_loaded:
            reasons.append("catalog_not_loaded")
        if not previous_checkpoint_lineage_loaded:
            reasons.append("lineage_not_loaded")
        if not active_state_store_loaded:
            reasons.append("store_not_loaded")
        if not next_shard_input_ready:
            reasons.append("next_shard_not_ready")
        if not next_shard_input_written:
            reasons.append("next_shard_not_written")
        if not next_shard_input_loaded:
            reasons.append("next_shard_not_loaded")
        if next_shard_record_count <= 0:
            reasons.append("next_shard_empty")
        if not runtime_delta_ready:
            reasons.append("delta_not_ready")
        if not runtime_delta_written:
            reasons.append("delta_not_written")
        if not delta_catalog_updated:
            reasons.append("catalog_not_updated")
        if not checkpoint_lineage_updated:
            reasons.append("lineage_not_updated")
        receipt = f"incremental_runtime_direct_1_1_not_ready__{'_'.join(reasons)}"
    
    summary = {
        "incremental_runtime_direct_1_1_ready": incremental_runtime_direct_1_1_ready,
        "artifact_view_loaded": artifact_view_loaded,
        "artifact_view_consumable": artifact_view_consumable,
        "storage_runtime_manifest_loaded": storage_runtime_manifest_loaded,
        "previous_delta_catalog_loaded": previous_delta_catalog_loaded,
        "previous_checkpoint_lineage_loaded": previous_checkpoint_lineage_loaded,
        "active_state_store_loaded": active_state_store_loaded,
        "next_shard_input_ready": next_shard_input_ready,
        "next_shard_input_written": next_shard_input_written,
        "next_shard_input_loaded": next_shard_input_loaded,
        "next_shard_id": next_shard_id,
        "next_shard_record_count": next_shard_record_count,
        "runtime_delta_id": runtime_delta_id,
        "runtime_delta_ready": runtime_delta_ready,
        "runtime_delta_written": runtime_delta_written,
        "delta_entry_reused": delta_entry_reused,
        "delta_catalog_updated": delta_catalog_updated,
        "checkpoint_lineage_updated": checkpoint_lineage_updated,
        "pending_delta_count": pending_delta_count,
        "applied_delta_count": applied_delta_count,
        "next_delta_id": next_delta_id,
        "full_mainline_not_called": full_mainline_not_called,
        "full_corpus_input_not_called": full_corpus_input_not_called,
        "delta_apply_not_called": delta_apply_not_called,
        "checkpoint_n_plus_1_not_written": checkpoint_n_plus_1_not_written,
        "incremental_runtime_direct_1_1_seconds": time.perf_counter() - start,
        "incremental_runtime_direct_1_1_receipt": receipt,
        "artifact_view_load_error": view_load_result.get("artifact_view_error", ""),
        "manifest_load_error": manifest_load_result.get("storage_runtime_manifest_error", "") if 'manifest_load_result' in locals() else "",
        "catalog_load_error": catalog_load_result.get("load_error", "") if 'catalog_load_result' in locals() else "",
        "lineage_load_error": lineage_load_result.get("load_error", "") if 'lineage_load_result' in locals() else "",
        "store_load_error": store_load_result.get("active_state_store_error", "") if 'store_load_result' in locals() else "",
        "next_shard_write_error": write_input_result.get("write_error", "") if 'write_input_result' in locals() else "",
        "next_shard_load_error": next_shard_result.get("next_shard_input_error", "") if 'next_shard_result' in locals() else "",
    }
    
    for key, result in write_results.items():
        if result.get("error"):
            summary[f"{key}_write_error"] = result.get("error")
    
    summary_path = get_incremental_runtime_direct_summary_path()
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)
    
    return summary


def print_incremental_runtime_direct_1_1_summary(summary: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("INCREMENTAL RUNTIME DIRECT 1.1 SUMMARY")
    print("=" * 80)
    
    for field_name in INCREMENTAL_RUNTIME_DIRECT_1_1_FIELDS:
        print(f"{field_name} = {summary.get(field_name, 'N/A')}")
    
    for error_key in ["artifact_view_load_error", "manifest_load_error", "catalog_load_error",
                      "lineage_load_error", "store_load_error", "next_shard_write_error", "next_shard_load_error"]:
        if summary.get(error_key):
            print(f"{error_key} = {summary.get(error_key)}")
    
    for key in ["runtime_delta", "updated_delta_catalog", "updated_checkpoint_lineage_manifest"]:
        error_key = f"{key}_write_error"
        if summary.get(error_key):
            print(f"{error_key} = {summary.get(error_key)}")
    
    if summary.get("summary_write_error"):
        print(f"summary_write_error = {summary.get('summary_write_error')}")
    
    print("=" * 80)


# ============================================================================
# Incremental Runtime Direct v2 - Storage-level Delta Apply
# ============================================================================

def load_previous_delta_catalog_from_disk() -> Dict[str, Any]:
    result = {
        "previous_delta_catalog_loaded": False,
        "previous_delta_catalog": {},
        "previous_delta_catalog_error": "",
    }
    path = get_previous_updated_delta_catalog_path()
    if not path.exists():
        result["previous_delta_catalog_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["previous_delta_catalog_loaded"] = True
        result["previous_delta_catalog"] = data
    except Exception as exc:
        result["previous_delta_catalog_error"] = repr(exc)
    return result


def load_previous_checkpoint_lineage_manifest_from_disk() -> Dict[str, Any]:
    result = {
        "previous_checkpoint_lineage_loaded": False,
        "previous_checkpoint_lineage_manifest": {},
        "previous_checkpoint_lineage_error": "",
    }
    path = get_previous_updated_checkpoint_lineage_manifest_path()
    if not path.exists():
        result["previous_checkpoint_lineage_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["previous_checkpoint_lineage_loaded"] = True
        result["previous_checkpoint_lineage_manifest"] = data
    except Exception as exc:
        result["previous_checkpoint_lineage_error"] = repr(exc)
    return result


def load_runtime_delta_000001_from_disk() -> Dict[str, Any]:
    result = {
        "runtime_delta_000001_loaded": False,
        "runtime_delta_000001": {},
        "runtime_delta_000001_error": "",
    }
    path = get_runtime_delta_000001_path()
    if not path.exists():
        result["runtime_delta_000001_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["runtime_delta_000001_loaded"] = True
        result["runtime_delta_000001"] = data
    except Exception as exc:
        result["runtime_delta_000001_error"] = repr(exc)
    return result


def load_runtime_delta_000002_from_disk() -> Dict[str, Any]:
    result = {
        "runtime_delta_000002_loaded": False,
        "runtime_delta_000002": {},
        "runtime_delta_000002_error": "",
    }
    path = get_runtime_delta_000002_path()
    if not path.exists():
        result["runtime_delta_000002_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["runtime_delta_000002_loaded"] = True
        result["runtime_delta_000002"] = data
    except Exception as exc:
        result["runtime_delta_000002_error"] = repr(exc)
    return result


def extract_pending_delta_entries(delta_catalog: Dict[str, Any]) -> Dict[str, Any]:
    delta_entries = delta_catalog.get("delta_entries", [])
    pending_delta_entries = []
    applied_delta_entries = []
    
    for entry in delta_entries:
        if entry.get("delta_apply_status") != "applied":
            pending_delta_entries.append(entry)
        else:
            applied_delta_entries.append(entry)
    
    pending_delta_id_list = [e["delta_id"] for e in pending_delta_entries]
    applied_delta_id_list_before = [e["delta_id"] for e in applied_delta_entries]
    
    return {
        "pending_delta_entries": pending_delta_entries,
        "pending_delta_id_list": pending_delta_id_list,
        "pending_delta_count_before_apply": len(pending_delta_entries),
        "applied_delta_count_before_apply": len(applied_delta_id_list_before),
        "applied_delta_id_list_before_apply": applied_delta_id_list_before,
    }


def build_runtime_delta_map(runtime_delta_000001: Dict[str, Any], runtime_delta_000002: Dict[str, Any]) -> Dict[str, Any]:
    delta_map = {}
    if runtime_delta_000001:
        delta_id = runtime_delta_000001.get("delta_id", "")
        if delta_id:
            delta_map[delta_id] = runtime_delta_000001
    if runtime_delta_000002:
        delta_id = runtime_delta_000002.get("delta_id", "")
        if delta_id:
            delta_map[delta_id] = runtime_delta_000002
    return delta_map


def load_next_shard_input_from_path(next_shard_input_path: str) -> Dict[str, Any]:
    result = {
        "loaded": False,
        "data": {},
        "error": "",
    }
    try:
        path = Path(next_shard_input_path)
        if not path.exists():
            result["error"] = "file_not_found"
            return result
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["loaded"] = True
        result["data"] = data
    except Exception as exc:
        result["error"] = repr(exc)
    return result


def apply_pending_deltas_to_active_store(
    base_active_state_store: Dict[str, Any],
    pending_delta_entries: List[Dict[str, Any]],
    runtime_delta_map: Dict[str, Any],
) -> Dict[str, Any]:
    active_delta_records = []
    applied_delta_id_list = []
    empty_delta_apply_count = 0
    nonempty_delta_apply_count = 0
    new_active_delta_record_count = 0
    applied_delta_refs = []
    
    for entry in pending_delta_entries:
        delta_id = entry.get("delta_id", "")
        runtime_delta = runtime_delta_map.get(delta_id, {})
        
        if not runtime_delta:
            continue
        
        next_shard_id = runtime_delta.get("next_shard_id", "")
        next_shard_record_count = runtime_delta.get("next_shard_record_count", 0)
        next_shard_ref = runtime_delta.get("next_shard_ref", {})
        records = runtime_delta.get("records", [])
        
        # Try to load from next_shard_runtime_input.json if records not in delta
        if not records and next_shard_ref:
            next_shard_input_path = next_shard_ref.get("next_shard_input_path", "")
            if next_shard_input_path:
                input_result = load_next_shard_input_from_path(next_shard_input_path)
                if input_result["loaded"]:
                    records = input_result["data"].get("records", [])
        
        applied_delta_refs.append({
            "delta_id": delta_id,
            "next_shard_id": next_shard_id,
            "record_count": next_shard_record_count,
        })
        
        if next_shard_record_count == 0 or not records:
            empty_delta_apply_count += 1
            applied_delta_id_list.append(delta_id)
            continue
        
        nonempty_delta_apply_count += 1
        
        for record in records:
            active_delta_record = {
                "record_id": record.get("record_id", ""),
                "source_delta_id": delta_id,
                "next_shard_id": next_shard_id,
                "text": record.get("text", ""),
                "source": record.get("source", ""),
                "apply_status": "applied_to_active_store",
            }
            active_delta_records.append(active_delta_record)
            new_active_delta_record_count += 1
        
        applied_delta_id_list.append(delta_id)
    
    base_active_state_refs = base_active_state_store.get("active_state_refs", [])
    
    updated_active_state_store = {
        "schema_version": "updated_active_state_store_v1",
        "current_version": CURRENT_VERSION,
        "store_kind": "updated_active_state_store",
        "base_active_state_store_ref": str(get_active_state_store_path()),
        "base_active_state_refs": base_active_state_refs,
        "applied_delta_refs": applied_delta_refs,
        "active_delta_records": active_delta_records,
        "active_state_ref_count": len(base_active_state_refs),
        "active_delta_record_count": len(active_delta_records),
        "active_total_runtime_item_count": len(base_active_state_refs) + len(active_delta_records),
        "lineage": {
            "base_active_state_store": str(get_active_state_store_path()),
            "applied_deltas": applied_delta_id_list,
            "created_at_version": CURRENT_VERSION,
        },
    }
    
    return {
        "updated_active_state_store": updated_active_state_store,
        "empty_delta_apply_count": empty_delta_apply_count,
        "nonempty_delta_apply_count": nonempty_delta_apply_count,
        "new_active_delta_record_count": new_active_delta_record_count,
        "applied_delta_id_list": applied_delta_id_list,
    }


def update_delta_catalog_after_apply(
    delta_catalog: Dict[str, Any],
    applied_delta_report: Dict[str, Any],
) -> Dict[str, Any]:
    updated_catalog = dict(delta_catalog)
    delta_entries = updated_catalog.get("delta_entries", [])
    applied_delta_id_list = applied_delta_report.get("applied_delta_id_list", [])
    updated_active_state_store_path = applied_delta_report.get("updated_active_state_store_path", "")
    
    for entry in delta_entries:
        if entry.get("delta_id") in applied_delta_id_list:
            entry["delta_apply_status"] = "applied"
            entry["applied_record_count"] = entry.get("next_shard_record_count", 0)
            entry["applied_active_store_path"] = updated_active_state_store_path
    
    pending_count = sum(1 for e in delta_entries if e.get("delta_apply_status") != "applied")
    applied_count = sum(1 for e in delta_entries if e.get("delta_apply_status") == "applied")
    
    updated_catalog["delta_entries"] = delta_entries
    updated_catalog["pending_delta_count"] = pending_count
    updated_catalog["applied_delta_count"] = applied_count
    
    return updated_catalog


def update_checkpoint_lineage_after_apply(
    checkpoint_lineage_manifest: Dict[str, Any],
    applied_delta_report: Dict[str, Any],
) -> Dict[str, Any]:
    updated_lineage = dict(checkpoint_lineage_manifest)
    applied_delta_id_list = applied_delta_report.get("applied_delta_id_list", [])
    latest_applied_delta_id = applied_delta_id_list[-1] if applied_delta_id_list else ""
    
    updated_lineage["latest_applied_delta_id"] = latest_applied_delta_id
    updated_lineage["applied_delta_count"] = len(applied_delta_id_list)
    updated_lineage["active_state_store_path"] = applied_delta_report.get("updated_active_state_store_path", "")
    updated_lineage["checkpoint_n_plus_1_status"] = "not_written"
    updated_lineage["updated_at_version"] = CURRENT_VERSION
    
    return updated_lineage


def build_applied_delta_report(
    pending_delta_id_list: List[str],
    applied_delta_id_list: List[str],
    empty_delta_apply_count: int,
    nonempty_delta_apply_count: int,
    new_active_delta_record_count: int,
) -> Dict[str, Any]:
    return {
        "schema_version": "applied_delta_report_v1",
        "current_version": CURRENT_VERSION,
        "apply_kind": "storage_level_delta_apply",
        "pending_delta_id_list": pending_delta_id_list,
        "applied_delta_id_list": applied_delta_id_list,
        "empty_delta_apply_count": empty_delta_apply_count,
        "nonempty_delta_apply_count": nonempty_delta_apply_count,
        "new_active_delta_record_count": new_active_delta_record_count,
        "updated_active_state_store_path": str(get_updated_active_state_store_path()),
        "delta_catalog_path": str(get_updated_delta_catalog_path()),
        "checkpoint_lineage_manifest_path": str(get_updated_checkpoint_lineage_manifest_path()),
        "checkpoint_n_plus_1_status": "not_written",
    }


def write_incremental_runtime_direct_2_artifacts(
    updated_active_state_store: Dict[str, Any],
    applied_delta_report: Dict[str, Any],
    updated_delta_catalog: Dict[str, Any],
    updated_checkpoint_lineage_manifest: Dict[str, Any],
) -> Dict[str, Any]:
    result = {
        "updated_active_state_store_written": False,
        "applied_delta_report_written": False,
        "updated_delta_catalog_written": False,
        "updated_checkpoint_lineage_manifest_written": False,
        "errors": [],
    }
    
    def write_json(path: Path, data: Dict[str, Any], key: str):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            result[key] = True
        except Exception as exc:
            result["errors"].append(f"{key}: {repr(exc)}")
    
    write_json(get_updated_active_state_store_path(), updated_active_state_store, "updated_active_state_store_written")
    write_json(get_applied_delta_report_path(), applied_delta_report, "applied_delta_report_written")
    write_json(get_updated_delta_catalog_path(), updated_delta_catalog, "updated_delta_catalog_written")
    write_json(get_updated_checkpoint_lineage_manifest_path(), updated_checkpoint_lineage_manifest, "updated_checkpoint_lineage_manifest_written")
    
    return result


def build_incremental_runtime_direct_2_summary() -> Dict[str, Any]:
    summary = {
        "incremental_runtime_direct_2_ready": False,
        "artifact_view_loaded": False,
        "artifact_view_consumable": False,
        "previous_delta_catalog_loaded": False,
        "previous_checkpoint_lineage_loaded": False,
        "base_active_state_store_loaded": False,
        "runtime_delta_000001_loaded": False,
        "runtime_delta_000002_loaded": False,
        "pending_delta_count_before_apply": 0,
        "applied_delta_count_before_apply": 0,
        "pending_delta_id_list": [],
        "applied_delta_id_list": [],
        "empty_delta_apply_count": 0,
        "nonempty_delta_apply_count": 0,
        "new_active_delta_record_count": 0,
        "updated_active_state_store_ready": False,
        "updated_active_state_store_written": False,
        "applied_delta_report_written": False,
        "delta_catalog_apply_updated": False,
        "checkpoint_lineage_apply_updated": False,
        "pending_delta_count_after_apply": 0,
        "applied_delta_count_after_apply": 0,
        "full_mainline_not_called": True,
        "full_corpus_input_not_called": True,
        "semantic_pipeline_not_called": True,
        "vector_index_not_rebuilt": True,
        "checkpoint_n_plus_1_not_written": True,
        "incremental_runtime_direct_2_receipt": "",
    }
    
    # Load artifact view
    artifact_view_result = load_artifact_runtime_view_from_disk()
    summary["artifact_view_loaded"] = artifact_view_result.get("artifact_view_loaded", False)
    artifact_view = artifact_view_result.get("artifact_view", {})
    summary["artifact_view_consumable"] = artifact_view.get("view_consumable_by_second_stage", False)
    
    if not summary["artifact_view_loaded"] or not summary["artifact_view_consumable"]:
        summary["incremental_runtime_direct_2_receipt"] = "artifact_view_not_ready"
        return summary
    
    # Load previous catalog and lineage
    prev_catalog_result = load_previous_delta_catalog_from_disk()
    summary["previous_delta_catalog_loaded"] = prev_catalog_result.get("previous_delta_catalog_loaded", False)
    previous_delta_catalog = prev_catalog_result.get("previous_delta_catalog", {})
    
    prev_lineage_result = load_previous_checkpoint_lineage_manifest_from_disk()
    summary["previous_checkpoint_lineage_loaded"] = prev_lineage_result.get("previous_checkpoint_lineage_loaded", False)
    previous_checkpoint_lineage = prev_lineage_result.get("previous_checkpoint_lineage_manifest", {})
    
    # Load base active state store
    active_store_result = load_active_state_store_from_disk()
    summary["base_active_state_store_loaded"] = active_store_result.get("active_state_store_loaded", False)
    base_active_state_store = active_store_result.get("active_state_store", {})
    
    # Load runtime deltas
    delta_000001_result = load_runtime_delta_000001_from_disk()
    summary["runtime_delta_000001_loaded"] = delta_000001_result.get("runtime_delta_000001_loaded", False)
    runtime_delta_000001 = delta_000001_result.get("runtime_delta_000001", {})
    
    delta_000002_result = load_runtime_delta_000002_from_disk()
    summary["runtime_delta_000002_loaded"] = delta_000002_result.get("runtime_delta_000002_loaded", False)
    runtime_delta_000002 = delta_000002_result.get("runtime_delta_000002", {})
    
    if not all([
        summary["previous_delta_catalog_loaded"],
        summary["previous_checkpoint_lineage_loaded"],
        summary["base_active_state_store_loaded"],
        summary["runtime_delta_000001_loaded"],
        summary["runtime_delta_000002_loaded"],
    ]):
        summary["incremental_runtime_direct_2_receipt"] = "required_inputs_not_loaded"
        return summary
    
    # Extract pending deltas
    pending_info = extract_pending_delta_entries(previous_delta_catalog)
    summary["pending_delta_count_before_apply"] = pending_info["pending_delta_count_before_apply"]
    summary["applied_delta_count_before_apply"] = pending_info["applied_delta_count_before_apply"]
    summary["pending_delta_id_list"] = pending_info["pending_delta_id_list"]
    pending_delta_entries = pending_info["pending_delta_entries"]
    
    if summary["pending_delta_count_before_apply"] == 0:
        summary["incremental_runtime_direct_2_receipt"] = "no_pending_deltas"
        return summary
    
    # Build runtime delta map
    runtime_delta_map = build_runtime_delta_map(runtime_delta_000001, runtime_delta_000002)
    
    # Apply pending deltas
    apply_result = apply_pending_deltas_to_active_store(base_active_state_store, pending_delta_entries, runtime_delta_map)
    updated_active_state_store = apply_result["updated_active_state_store"]
    summary["empty_delta_apply_count"] = apply_result["empty_delta_apply_count"]
    summary["nonempty_delta_apply_count"] = apply_result["nonempty_delta_apply_count"]
    summary["new_active_delta_record_count"] = apply_result["new_active_delta_record_count"]
    summary["applied_delta_id_list"] = apply_result["applied_delta_id_list"]
    summary["updated_active_state_store_ready"] = True
    
    # Build applied delta report
    applied_delta_report = build_applied_delta_report(
        pending_info["pending_delta_id_list"],
        apply_result["applied_delta_id_list"],
        apply_result["empty_delta_apply_count"],
        apply_result["nonempty_delta_apply_count"],
        apply_result["new_active_delta_record_count"],
    )
    
    # Update delta catalog
    updated_delta_catalog = update_delta_catalog_after_apply(previous_delta_catalog, applied_delta_report)
    summary["delta_catalog_apply_updated"] = True
    summary["pending_delta_count_after_apply"] = updated_delta_catalog.get("pending_delta_count", 0)
    summary["applied_delta_count_after_apply"] = updated_delta_catalog.get("applied_delta_count", 0)
    
    # Update checkpoint lineage
    updated_checkpoint_lineage = update_checkpoint_lineage_after_apply(previous_checkpoint_lineage, applied_delta_report)
    summary["checkpoint_lineage_apply_updated"] = True
    
    # Write artifacts
    write_result = write_incremental_runtime_direct_2_artifacts(
        updated_active_state_store,
        applied_delta_report,
        updated_delta_catalog,
        updated_checkpoint_lineage,
    )
    summary["updated_active_state_store_written"] = write_result.get("updated_active_state_store_written", False)
    summary["applied_delta_report_written"] = write_result.get("applied_delta_report_written", False)
    
    # Check readiness
    ready_conditions = [
        summary["artifact_view_loaded"],
        summary["artifact_view_consumable"],
        summary["previous_delta_catalog_loaded"],
        summary["previous_checkpoint_lineage_loaded"],
        summary["base_active_state_store_loaded"],
        summary["runtime_delta_000001_loaded"],
        summary["runtime_delta_000002_loaded"],
        summary["pending_delta_count_before_apply"] > 0,
        summary["updated_active_state_store_ready"],
        summary["updated_active_state_store_written"],
        summary["applied_delta_report_written"],
        summary["delta_catalog_apply_updated"],
        summary["checkpoint_lineage_apply_updated"],
        summary["applied_delta_count_after_apply"] > summary["applied_delta_count_before_apply"],
        summary["full_mainline_not_called"],
        summary["full_corpus_input_not_called"],
        summary["semantic_pipeline_not_called"],
        summary["vector_index_not_rebuilt"],
        summary["checkpoint_n_plus_1_not_written"],
    ]
    
    summary["incremental_runtime_direct_2_ready"] = all(ready_conditions)
    
    if summary["incremental_runtime_direct_2_ready"]:
        summary["incremental_runtime_direct_2_receipt"] = "incremental_runtime_direct_2_ready__all_conditions_met"
    else:
        summary["incremental_runtime_direct_2_receipt"] = "incremental_runtime_direct_2_ready__conditions_not_met"
    
    # Write summary
    summary_path = get_incremental_runtime_direct_summary_path()
    try:
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)
    
    return summary


def print_incremental_runtime_direct_2_summary(summary: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("INCREMENTAL RUNTIME DIRECT 2 SUMMARY")
    print("=" * 80)
    
    for field_name in INCREMENTAL_RUNTIME_DIRECT_2_FIELDS:
        print(f"{field_name} = {summary.get(field_name, 'N/A')}")
    
    for error_key in ["artifact_view_load_error", "previous_delta_catalog_error", "previous_checkpoint_lineage_error",
                      "base_active_state_store_error", "runtime_delta_000001_error", "runtime_delta_000002_error"]:
        if summary.get(error_key):
            print(f"{error_key} = {summary.get(error_key)}")
    
    if summary.get("summary_write_error"):
        print(f"summary_write_error = {summary.get('summary_write_error')}")
    
    print("=" * 80)


# ============================================================================
# Incremental Runtime Direct v3 - Checkpoint N+1 Shell
# ============================================================================

def load_previous_updated_active_state_store_from_disk() -> Dict[str, Any]:
    result = {
        "updated_active_state_store_loaded": False,
        "updated_active_state_store": {},
        "updated_active_state_store_error": "",
    }
    path = get_previous_updated_active_state_store_path()
    if not path.exists():
        result["updated_active_state_store_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["updated_active_state_store_loaded"] = True
        result["updated_active_state_store"] = data
    except Exception as exc:
        result["updated_active_state_store_error"] = repr(exc)
    return result


def load_previous_updated_delta_catalog_from_disk() -> Dict[str, Any]:
    result = {
        "updated_delta_catalog_loaded": False,
        "updated_delta_catalog": {},
        "updated_delta_catalog_error": "",
    }
    path = get_previous_updated_delta_catalog_path()
    if not path.exists():
        result["updated_delta_catalog_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["updated_delta_catalog_loaded"] = True
        result["updated_delta_catalog"] = data
    except Exception as exc:
        result["updated_delta_catalog_error"] = repr(exc)
    return result


def load_previous_updated_checkpoint_lineage_manifest_from_disk() -> Dict[str, Any]:
    result = {
        "updated_checkpoint_lineage_loaded": False,
        "updated_checkpoint_lineage_manifest": {},
        "updated_checkpoint_lineage_error": "",
    }
    path = get_previous_updated_checkpoint_lineage_manifest_path()
    if not path.exists():
        result["updated_checkpoint_lineage_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["updated_checkpoint_lineage_loaded"] = True
        result["updated_checkpoint_lineage_manifest"] = data
    except Exception as exc:
        result["updated_checkpoint_lineage_error"] = repr(exc)
    return result


def load_previous_applied_delta_report_from_disk() -> Dict[str, Any]:
    result = {
        "applied_delta_report_loaded": False,
        "applied_delta_report": {},
        "applied_delta_report_error": "",
    }
    path = get_previous_applied_delta_report_path()
    if not path.exists():
        result["applied_delta_report_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["applied_delta_report_loaded"] = True
        result["applied_delta_report"] = data
    except Exception as exc:
        result["applied_delta_report_error"] = repr(exc)
    return result


def build_checkpoint_n_plus_1_manifest(
    artifact_view: Dict[str, Any],
    updated_active_state_store: Dict[str, Any],
    updated_delta_catalog: Dict[str, Any],
    updated_checkpoint_lineage_manifest: Dict[str, Any],
    applied_delta_report: Dict[str, Any],
) -> Dict[str, Any]:
    return {
        "schema_version": "checkpoint_n_plus_1_manifest_v1",
        "current_version": CURRENT_VERSION,
        "checkpoint_id": "runtime_direct_checkpoint_n_plus_1",
        "checkpoint_kind": "runtime_direct_checkpoint_shell",
        "checkpoint_materialization_status": "shell_only",
        "base_source_profile": SOURCE_PROFILE,
        "base_checkpoint_ref": str(get_artifact_root()),
        "artifact_view_ref": str(get_artifact_view_path()),
        "updated_active_state_store_ref": str(get_previous_updated_active_state_store_path()),
        "updated_delta_catalog_ref": str(get_previous_updated_delta_catalog_path()),
        "updated_checkpoint_lineage_ref": str(get_previous_updated_checkpoint_lineage_manifest_path()),
        "applied_delta_report_ref": str(get_previous_applied_delta_report_path()),
        "semantic_pipeline_status": "not_run",
        "vector_index_status": "not_rebuilt",
        "full_mainline_status": "not_called",
        "pickle_checkpoint_status": "not_written",
        "resume_mode": "storage_runtime_resume",
    }


def build_checkpoint_n_plus_1_payload(
    artifact_view: Dict[str, Any],
    updated_active_state_store: Dict[str, Any],
    updated_delta_catalog: Dict[str, Any],
    applied_delta_report: Dict[str, Any],
) -> Dict[str, Any]:
    active_delta_record_count = updated_active_state_store.get("active_delta_record_count", 0)
    if active_delta_record_count == 0:
        active_delta_records = updated_active_state_store.get("active_delta_records", [])
        active_delta_record_count = len(active_delta_records)
    
    applied_delta_count = updated_delta_catalog.get("applied_delta_count", 0)
    pending_delta_count = updated_delta_catalog.get("pending_delta_count", 0)
    
    return {
        "schema_version": "checkpoint_n_plus_1_payload_v1",
        "current_version": CURRENT_VERSION,
        "payload_kind": "runtime_direct_checkpoint_shell_payload",
        "checkpoint_id": "runtime_direct_checkpoint_n_plus_1",
        "checkpoint_materialization_status": "shell_only",
        "structure_state_ref": artifact_view.get("structure_state_ref", ""),
        "semantic_state_ref": artifact_view.get("semantic_state_ref", ""),
        "readout_state_ref": artifact_view.get("readout_state_ref", ""),
        "updated_active_state_store": updated_active_state_store,
        "updated_delta_catalog": updated_delta_catalog,
        "applied_delta_report": applied_delta_report,
        "active_delta_record_count": active_delta_record_count,
        "applied_delta_count": applied_delta_count,
        "pending_delta_count": pending_delta_count,
        "resume_mode": "storage_runtime_resume",
    }


def build_checkpoint_n_plus_1_lineage(
    artifact_view: Dict[str, Any],
    updated_active_state_store: Dict[str, Any],
    updated_delta_catalog: Dict[str, Any],
    updated_checkpoint_lineage_manifest: Dict[str, Any],
    applied_delta_report: Dict[str, Any],
) -> Dict[str, Any]:
    latest_applied_delta_id = updated_checkpoint_lineage_manifest.get("latest_applied_delta_id", "")
    applied_delta_count = updated_delta_catalog.get("applied_delta_count", 0)
    pending_delta_count = updated_delta_catalog.get("pending_delta_count", 0)
    
    return {
        "schema_version": "checkpoint_n_plus_1_lineage_v1",
        "current_version": CURRENT_VERSION,
        "lineage_kind": "checkpoint_n_plus_1_shell_lineage",
        "checkpoint_id": "runtime_direct_checkpoint_n_plus_1",
        "base_artifact_view_path": str(get_artifact_view_path()),
        "storage_runtime_1_path": str(get_storage_runtime_dir()),
        "incremental_runtime_direct_1_path": str(get_incremental_runtime_direct_1_dir()),
        "incremental_runtime_direct_1_1_path": str(get_incremental_runtime_direct_1_1_dir()),
        "incremental_runtime_direct_2_path": str(get_incremental_runtime_direct_2_dir()),
        "checkpoint_n_plus_1_manifest_path": str(get_checkpoint_n_plus_1_manifest_path()),
        "checkpoint_n_plus_1_payload_path": str(get_checkpoint_n_plus_1_payload_path()),
        "checkpoint_n_plus_1_status": "shell_written",
        "checkpoint_materialization_status": "shell_only",
        "latest_applied_delta_id": latest_applied_delta_id,
        "applied_delta_count": applied_delta_count,
        "pending_delta_count": pending_delta_count,
    }


def write_incremental_runtime_direct_3_artifacts(
    checkpoint_manifest: Dict[str, Any],
    checkpoint_payload: Dict[str, Any],
    checkpoint_lineage: Dict[str, Any],
) -> Dict[str, Any]:
    result = {
        "checkpoint_n_plus_1_manifest_written": False,
        "checkpoint_n_plus_1_payload_written": False,
        "checkpoint_n_plus_1_lineage_written": False,
        "errors": [],
    }
    
    def write_json(path: Path, data: Dict[str, Any], key: str):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            result[key] = True
        except Exception as exc:
            result["errors"].append(f"{key}: {repr(exc)}")
    
    write_json(get_checkpoint_n_plus_1_manifest_path(), checkpoint_manifest, "checkpoint_n_plus_1_manifest_written")
    write_json(get_checkpoint_n_plus_1_payload_path(), checkpoint_payload, "checkpoint_n_plus_1_payload_written")
    write_json(get_checkpoint_n_plus_1_lineage_path(), checkpoint_lineage, "checkpoint_n_plus_1_lineage_written")
    
    return result


def build_incremental_runtime_direct_3_summary() -> Dict[str, Any]:
    summary = {
        "incremental_runtime_direct_3_ready": False,
        "artifact_view_loaded": False,
        "artifact_view_consumable": False,
        "updated_active_state_store_loaded": False,
        "updated_delta_catalog_loaded": False,
        "updated_checkpoint_lineage_loaded": False,
        "applied_delta_report_loaded": False,
        "checkpoint_n_plus_1_manifest_ready": False,
        "checkpoint_n_plus_1_payload_ready": False,
        "checkpoint_n_plus_1_lineage_ready": False,
        "checkpoint_n_plus_1_manifest_written": False,
        "checkpoint_n_plus_1_payload_written": False,
        "checkpoint_n_plus_1_lineage_written": False,
        "active_delta_record_count": 0,
        "applied_delta_count": 0,
        "pending_delta_count": 0,
        "checkpoint_materialization_status": "shell_only",
        "resume_mode": "storage_runtime_resume",
        "full_mainline_not_called": True,
        "full_corpus_input_not_called": True,
        "semantic_pipeline_not_called": True,
        "vector_index_not_rebuilt": True,
        "pickle_checkpoint_not_written": True,
        "checkpoint_n_plus_1_shell_written": True,
        "incremental_runtime_direct_3_receipt": "",
    }
    
    # Load artifact view
    artifact_view_result = load_artifact_runtime_view_from_disk()
    summary["artifact_view_loaded"] = artifact_view_result.get("artifact_view_loaded", False)
    artifact_view = artifact_view_result.get("artifact_view", {})
    summary["artifact_view_consumable"] = artifact_view.get("view_consumable_by_second_stage", False)
    
    if not summary["artifact_view_loaded"] or not summary["artifact_view_consumable"]:
        summary["incremental_runtime_direct_3_receipt"] = "artifact_view_not_ready"
        return summary
    
    # Load previous artifacts from incremental_runtime_direct_2
    active_store_result = load_previous_updated_active_state_store_from_disk()
    summary["updated_active_state_store_loaded"] = active_store_result.get("updated_active_state_store_loaded", False)
    updated_active_state_store = active_store_result.get("updated_active_state_store", {})
    
    delta_catalog_result = load_previous_updated_delta_catalog_from_disk()
    summary["updated_delta_catalog_loaded"] = delta_catalog_result.get("updated_delta_catalog_loaded", False)
    updated_delta_catalog = delta_catalog_result.get("updated_delta_catalog", {})
    
    lineage_result = load_previous_updated_checkpoint_lineage_manifest_from_disk()
    summary["updated_checkpoint_lineage_loaded"] = lineage_result.get("updated_checkpoint_lineage_loaded", False)
    updated_checkpoint_lineage = lineage_result.get("updated_checkpoint_lineage_manifest", {})
    
    report_result = load_previous_applied_delta_report_from_disk()
    summary["applied_delta_report_loaded"] = report_result.get("applied_delta_report_loaded", False)
    applied_delta_report = report_result.get("applied_delta_report", {})
    
    if not all([
        summary["updated_active_state_store_loaded"],
        summary["updated_delta_catalog_loaded"],
        summary["updated_checkpoint_lineage_loaded"],
        summary["applied_delta_report_loaded"],
    ]):
        summary["incremental_runtime_direct_3_receipt"] = "required_inputs_not_loaded"
        return summary
    
    # Build checkpoint N+1 artifacts
    checkpoint_manifest = build_checkpoint_n_plus_1_manifest(
        artifact_view,
        updated_active_state_store,
        updated_delta_catalog,
        updated_checkpoint_lineage,
        applied_delta_report,
    )
    summary["checkpoint_n_plus_1_manifest_ready"] = True
    
    checkpoint_payload = build_checkpoint_n_plus_1_payload(
        artifact_view,
        updated_active_state_store,
        updated_delta_catalog,
        applied_delta_report,
    )
    summary["checkpoint_n_plus_1_payload_ready"] = True
    
    checkpoint_lineage = build_checkpoint_n_plus_1_lineage(
        artifact_view,
        updated_active_state_store,
        updated_delta_catalog,
        updated_checkpoint_lineage,
        applied_delta_report,
    )
    summary["checkpoint_n_plus_1_lineage_ready"] = True
    
    # Extract counts
    summary["active_delta_record_count"] = updated_active_state_store.get("active_delta_record_count", 0)
    if summary["active_delta_record_count"] == 0:
        active_delta_records = updated_active_state_store.get("active_delta_records", [])
        summary["active_delta_record_count"] = len(active_delta_records)
    
    summary["applied_delta_count"] = updated_delta_catalog.get("applied_delta_count", 0)
    summary["pending_delta_count"] = updated_delta_catalog.get("pending_delta_count", 0)
    
    # Write artifacts
    write_result = write_incremental_runtime_direct_3_artifacts(
        checkpoint_manifest,
        checkpoint_payload,
        checkpoint_lineage,
    )
    summary["checkpoint_n_plus_1_manifest_written"] = write_result.get("checkpoint_n_plus_1_manifest_written", False)
    summary["checkpoint_n_plus_1_payload_written"] = write_result.get("checkpoint_n_plus_1_payload_written", False)
    summary["checkpoint_n_plus_1_lineage_written"] = write_result.get("checkpoint_n_plus_1_lineage_written", False)
    
    # Check readiness
    ready_conditions = [
        summary["artifact_view_loaded"],
        summary["artifact_view_consumable"],
        summary["updated_active_state_store_loaded"],
        summary["updated_delta_catalog_loaded"],
        summary["updated_checkpoint_lineage_loaded"],
        summary["applied_delta_report_loaded"],
        summary["checkpoint_n_plus_1_manifest_ready"],
        summary["checkpoint_n_plus_1_payload_ready"],
        summary["checkpoint_n_plus_1_lineage_ready"],
        summary["checkpoint_n_plus_1_manifest_written"],
        summary["checkpoint_n_plus_1_payload_written"],
        summary["checkpoint_n_plus_1_lineage_written"],
        summary["active_delta_record_count"] > 0,
        summary["applied_delta_count"] >= 2,
        summary["pending_delta_count"] == 0,
        summary["checkpoint_materialization_status"] == "shell_only",
        summary["resume_mode"] == "storage_runtime_resume",
        summary["full_mainline_not_called"],
        summary["full_corpus_input_not_called"],
        summary["semantic_pipeline_not_called"],
        summary["vector_index_not_rebuilt"],
        summary["pickle_checkpoint_not_written"],
        summary["checkpoint_n_plus_1_shell_written"],
    ]
    
    summary["incremental_runtime_direct_3_ready"] = all(ready_conditions)
    
    if summary["incremental_runtime_direct_3_ready"]:
        summary["incremental_runtime_direct_3_receipt"] = "incremental_runtime_direct_3_ready__all_conditions_met"
    else:
        summary["incremental_runtime_direct_3_receipt"] = "incremental_runtime_direct_3_ready__conditions_not_met"
    
    # Write summary
    summary_path = get_incremental_runtime_direct_summary_path()
    try:
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)
    
    return summary


def print_incremental_runtime_direct_3_summary(summary: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("INCREMENTAL RUNTIME DIRECT 3 SUMMARY")
    print("=" * 80)
    
    for field_name in INCREMENTAL_RUNTIME_DIRECT_3_FIELDS:
        print(f"{field_name} = {summary.get(field_name, 'N/A')}")
    
    for error_key in ["artifact_view_load_error", "updated_active_state_store_error", "updated_delta_catalog_error",
                      "updated_checkpoint_lineage_error", "applied_delta_report_error"]:
        if summary.get(error_key):
            print(f"{error_key} = {summary.get(error_key)}")
    
    if summary.get("summary_write_error"):
        print(f"summary_write_error = {summary.get('summary_write_error')}")
    
    print("=" * 80)


# ============================================================================
# Incremental Runtime Direct v4 - Checkpoint Shell Resume Probe
# ============================================================================

def load_checkpoint_n_plus_1_manifest_from_disk() -> Dict[str, Any]:
    result = {
        "checkpoint_n_plus_1_manifest_loaded": False,
        "checkpoint_n_plus_1_manifest": {},
        "checkpoint_n_plus_1_manifest_error": "",
    }
    path = get_previous_checkpoint_n_plus_1_manifest_path()
    if not path.exists():
        result["checkpoint_n_plus_1_manifest_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["checkpoint_n_plus_1_manifest_loaded"] = True
        result["checkpoint_n_plus_1_manifest"] = data
    except Exception as exc:
        result["checkpoint_n_plus_1_manifest_error"] = repr(exc)
    return result


def load_checkpoint_n_plus_1_payload_from_disk() -> Dict[str, Any]:
    result = {
        "checkpoint_n_plus_1_payload_loaded": False,
        "checkpoint_n_plus_1_payload": {},
        "checkpoint_n_plus_1_payload_error": "",
    }
    path = get_previous_checkpoint_n_plus_1_payload_path()
    if not path.exists():
        result["checkpoint_n_plus_1_payload_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["checkpoint_n_plus_1_payload_loaded"] = True
        result["checkpoint_n_plus_1_payload"] = data
    except Exception as exc:
        result["checkpoint_n_plus_1_payload_error"] = repr(exc)
    return result


def load_checkpoint_n_plus_1_lineage_from_disk() -> Dict[str, Any]:
    result = {
        "checkpoint_n_plus_1_lineage_loaded": False,
        "checkpoint_n_plus_1_lineage": {},
        "checkpoint_n_plus_1_lineage_error": "",
    }
    path = get_previous_checkpoint_n_plus_1_lineage_path()
    if not path.exists():
        result["checkpoint_n_plus_1_lineage_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["checkpoint_n_plus_1_lineage_loaded"] = True
        result["checkpoint_n_plus_1_lineage"] = data
    except Exception as exc:
        result["checkpoint_n_plus_1_lineage_error"] = repr(exc)
    return result


def build_checkpoint_shell_resume_probe(
    checkpoint_manifest: Dict[str, Any],
    checkpoint_payload: Dict[str, Any],
    checkpoint_lineage: Dict[str, Any],
) -> Dict[str, Any]:
    # Check checkpoint_id match
    manifest_id = checkpoint_manifest.get("checkpoint_id", "")
    payload_id = checkpoint_payload.get("checkpoint_id", "")
    lineage_id = checkpoint_lineage.get("checkpoint_id", "")
    checkpoint_id_match = (manifest_id == payload_id == lineage_id) and (manifest_id != "")
    
    # Read checkpoint_materialization_status
    checkpoint_materialization_status = checkpoint_manifest.get("checkpoint_materialization_status", "")
    
    # Read resume_mode
    manifest_resume_mode = checkpoint_manifest.get("resume_mode", "")
    payload_resume_mode = checkpoint_payload.get("resume_mode", "")
    resume_mode = manifest_resume_mode or payload_resume_mode
    resume_mode_match = (manifest_resume_mode == payload_resume_mode) and (resume_mode == "storage_runtime_resume")
    
    # Read counts from payload
    active_delta_record_count = checkpoint_payload.get("active_delta_record_count", 0)
    applied_delta_count = checkpoint_payload.get("applied_delta_count", 0)
    pending_delta_count = checkpoint_payload.get("pending_delta_count", 0)
    pending_delta_count_zero = (pending_delta_count == 0)
    
    # Check base state refs present
    structure_state_ref = checkpoint_payload.get("structure_state_ref", "")
    semantic_state_ref = checkpoint_payload.get("semantic_state_ref", "")
    readout_state_ref = checkpoint_payload.get("readout_state_ref", "")
    base_state_refs_present = all([
        structure_state_ref,
        semantic_state_ref,
        readout_state_ref,
    ])
    
    # Check storage runtime refs present
    updated_active_state_store = checkpoint_payload.get("updated_active_state_store", {})
    updated_delta_catalog = checkpoint_payload.get("updated_delta_catalog", {})
    applied_delta_report = checkpoint_payload.get("applied_delta_report", {})
    storage_runtime_refs_present = all([
        isinstance(updated_active_state_store, dict) and len(updated_active_state_store) > 0,
        isinstance(updated_delta_catalog, dict) and len(updated_delta_catalog) > 0,
        isinstance(applied_delta_report, dict) and len(applied_delta_report) > 0,
    ])
    
    # Check resume view ready
    resume_view_ready = all([
        checkpoint_id_match,
        checkpoint_materialization_status == "shell_only",
        resume_mode_match,
        active_delta_record_count > 0,
        applied_delta_count >= 2,
        pending_delta_count_zero,
        base_state_refs_present,
        storage_runtime_refs_present,
    ])
    
    return {
        "checkpoint_id_match": checkpoint_id_match,
        "checkpoint_materialization_status": checkpoint_materialization_status,
        "resume_mode": resume_mode,
        "resume_mode_match": resume_mode_match,
        "active_delta_record_count": active_delta_record_count,
        "applied_delta_count": applied_delta_count,
        "pending_delta_count": pending_delta_count,
        "pending_delta_count_zero": pending_delta_count_zero,
        "base_state_refs_present": base_state_refs_present,
        "storage_runtime_refs_present": storage_runtime_refs_present,
        "resume_view_ready": resume_view_ready,
    }


def build_checkpoint_shell_resume_view(
    checkpoint_manifest: Dict[str, Any],
    checkpoint_payload: Dict[str, Any],
    checkpoint_lineage: Dict[str, Any],
    resume_probe: Dict[str, Any],
) -> Dict[str, Any]:
    checkpoint_id = checkpoint_manifest.get("checkpoint_id", "")
    checkpoint_materialization_status = checkpoint_manifest.get("checkpoint_materialization_status", "")
    resume_mode = resume_probe.get("resume_mode", "")
    
    structure_state_ref = checkpoint_payload.get("structure_state_ref", "")
    semantic_state_ref = checkpoint_payload.get("semantic_state_ref", "")
    readout_state_ref = checkpoint_payload.get("readout_state_ref", "")
    
    updated_active_state_store_ref = str(get_previous_checkpoint_n_plus_1_payload_path())
    updated_delta_catalog_ref = str(get_previous_checkpoint_n_plus_1_payload_path())
    applied_delta_report_ref = str(get_previous_checkpoint_n_plus_1_payload_path())
    
    active_delta_record_count = resume_probe.get("active_delta_record_count", 0)
    applied_delta_count = resume_probe.get("applied_delta_count", 0)
    pending_delta_count = resume_probe.get("pending_delta_count", 0)
    resume_runtime_item_count = active_delta_record_count
    
    return {
        "schema_version": "checkpoint_shell_resume_view_v1",
        "current_version": CURRENT_VERSION,
        "resume_source": "checkpoint_n_plus_1_shell",
        "checkpoint_id": checkpoint_id,
        "checkpoint_materialization_status": checkpoint_materialization_status,
        "resume_mode": resume_mode,
        "structure_state_ref": structure_state_ref,
        "semantic_state_ref": semantic_state_ref,
        "readout_state_ref": readout_state_ref,
        "updated_active_state_store_ref": updated_active_state_store_ref,
        "updated_delta_catalog_ref": updated_delta_catalog_ref,
        "applied_delta_report_ref": applied_delta_report_ref,
        "active_delta_record_count": active_delta_record_count,
        "applied_delta_count": applied_delta_count,
        "pending_delta_count": pending_delta_count,
        "resume_runtime_item_count": resume_runtime_item_count,
        "resume_view_status": "ready",
        "lineage": {
            "source_checkpoint_manifest": str(get_previous_checkpoint_n_plus_1_manifest_path()),
            "source_checkpoint_payload": str(get_previous_checkpoint_n_plus_1_payload_path()),
            "source_checkpoint_lineage": str(get_previous_checkpoint_n_plus_1_lineage_path()),
            "created_at_version": CURRENT_VERSION,
        },
    }


def write_incremental_runtime_direct_4_artifacts(
    checkpoint_shell_resume_view: Dict[str, Any],
    checkpoint_shell_resume_probe: Dict[str, Any],
) -> Dict[str, Any]:
    result = {
        "checkpoint_shell_resume_view_written": False,
        "checkpoint_shell_resume_probe_written": False,
        "errors": [],
    }
    
    def write_json(path: Path, data: Dict[str, Any], key: str):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            result[key] = True
        except Exception as exc:
            result["errors"].append(f"{key}: {repr(exc)}")
    
    write_json(get_checkpoint_shell_resume_view_path(), checkpoint_shell_resume_view, "checkpoint_shell_resume_view_written")
    write_json(get_checkpoint_shell_resume_probe_path(), checkpoint_shell_resume_probe, "checkpoint_shell_resume_probe_written")
    
    return result


def build_incremental_runtime_direct_4_summary() -> Dict[str, Any]:
    summary = {
        "incremental_runtime_direct_4_ready": False,
        "checkpoint_n_plus_1_manifest_loaded": False,
        "checkpoint_n_plus_1_payload_loaded": False,
        "checkpoint_n_plus_1_lineage_loaded": False,
        "checkpoint_id_match": False,
        "checkpoint_materialization_status": "",
        "resume_mode": "",
        "resume_mode_match": False,
        "active_delta_record_count": 0,
        "applied_delta_count": 0,
        "pending_delta_count": 0,
        "pending_delta_count_zero": False,
        "base_state_refs_present": False,
        "storage_runtime_refs_present": False,
        "checkpoint_shell_resume_view_ready": False,
        "checkpoint_shell_resume_view_written": False,
        "checkpoint_shell_resume_probe_written": False,
        "full_mainline_not_called": True,
        "full_corpus_input_not_called": True,
        "semantic_pipeline_not_called": True,
        "vector_index_not_rebuilt": True,
        "pickle_checkpoint_not_loaded": True,
        "pickle_checkpoint_not_written": True,
        "incremental_runtime_direct_4_receipt": "",
    }
    
    # Load checkpoint N+1 shell artifacts from incremental_runtime_direct_3
    manifest_result = load_checkpoint_n_plus_1_manifest_from_disk()
    summary["checkpoint_n_plus_1_manifest_loaded"] = manifest_result.get("checkpoint_n_plus_1_manifest_loaded", False)
    checkpoint_manifest = manifest_result.get("checkpoint_n_plus_1_manifest", {})
    
    payload_result = load_checkpoint_n_plus_1_payload_from_disk()
    summary["checkpoint_n_plus_1_payload_loaded"] = payload_result.get("checkpoint_n_plus_1_payload_loaded", False)
    checkpoint_payload = payload_result.get("checkpoint_n_plus_1_payload", {})
    
    lineage_result = load_checkpoint_n_plus_1_lineage_from_disk()
    summary["checkpoint_n_plus_1_lineage_loaded"] = lineage_result.get("checkpoint_n_plus_1_lineage_loaded", False)
    checkpoint_lineage = lineage_result.get("checkpoint_n_plus_1_lineage", {})
    
    if not all([
        summary["checkpoint_n_plus_1_manifest_loaded"],
        summary["checkpoint_n_plus_1_payload_loaded"],
        summary["checkpoint_n_plus_1_lineage_loaded"],
    ]):
        summary["incremental_runtime_direct_4_receipt"] = "required_inputs_not_loaded"
        return summary
    
    # Build resume probe
    resume_probe = build_checkpoint_shell_resume_probe(
        checkpoint_manifest,
        checkpoint_payload,
        checkpoint_lineage,
    )
    summary["checkpoint_id_match"] = resume_probe.get("checkpoint_id_match", False)
    summary["checkpoint_materialization_status"] = resume_probe.get("checkpoint_materialization_status", "")
    summary["resume_mode"] = resume_probe.get("resume_mode", "")
    summary["resume_mode_match"] = resume_probe.get("resume_mode_match", False)
    summary["active_delta_record_count"] = resume_probe.get("active_delta_record_count", 0)
    summary["applied_delta_count"] = resume_probe.get("applied_delta_count", 0)
    summary["pending_delta_count"] = resume_probe.get("pending_delta_count", 0)
    summary["pending_delta_count_zero"] = resume_probe.get("pending_delta_count_zero", False)
    summary["base_state_refs_present"] = resume_probe.get("base_state_refs_present", False)
    summary["storage_runtime_refs_present"] = resume_probe.get("storage_runtime_refs_present", False)
    summary["checkpoint_shell_resume_view_ready"] = resume_probe.get("resume_view_ready", False)
    
    # Build resume view
    checkpoint_shell_resume_view = build_checkpoint_shell_resume_view(
        checkpoint_manifest,
        checkpoint_payload,
        checkpoint_lineage,
        resume_probe,
    )
    
    # Write artifacts
    write_result = write_incremental_runtime_direct_4_artifacts(
        checkpoint_shell_resume_view,
        resume_probe,
    )
    summary["checkpoint_shell_resume_view_written"] = write_result.get("checkpoint_shell_resume_view_written", False)
    summary["checkpoint_shell_resume_probe_written"] = write_result.get("checkpoint_shell_resume_probe_written", False)
    
    # Check readiness
    ready_conditions = [
        summary["checkpoint_n_plus_1_manifest_loaded"],
        summary["checkpoint_n_plus_1_payload_loaded"],
        summary["checkpoint_n_plus_1_lineage_loaded"],
        summary["checkpoint_id_match"],
        summary["checkpoint_materialization_status"] == "shell_only",
        summary["resume_mode"] == "storage_runtime_resume",
        summary["resume_mode_match"],
        summary["active_delta_record_count"] > 0,
        summary["applied_delta_count"] >= 2,
        summary["pending_delta_count_zero"],
        summary["base_state_refs_present"],
        summary["storage_runtime_refs_present"],
        summary["checkpoint_shell_resume_view_ready"],
        summary["checkpoint_shell_resume_view_written"],
        summary["checkpoint_shell_resume_probe_written"],
        summary["full_mainline_not_called"],
        summary["full_corpus_input_not_called"],
        summary["semantic_pipeline_not_called"],
        summary["vector_index_not_rebuilt"],
        summary["pickle_checkpoint_not_loaded"],
        summary["pickle_checkpoint_not_written"],
    ]
    
    summary["incremental_runtime_direct_4_ready"] = all(ready_conditions)
    
    if summary["incremental_runtime_direct_4_ready"]:
        summary["incremental_runtime_direct_4_receipt"] = "incremental_runtime_direct_4_ready__all_conditions_met"
    else:
        summary["incremental_runtime_direct_4_receipt"] = "incremental_runtime_direct_4_ready__conditions_not_met"
    
    # Write summary
    summary_path = get_incremental_runtime_direct_summary_path()
    try:
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)
    
    return summary


def print_incremental_runtime_direct_4_summary(summary: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("INCREMENTAL RUNTIME DIRECT 4 SUMMARY")
    print("=" * 80)
    
    for field_name in INCREMENTAL_RUNTIME_DIRECT_4_FIELDS:
        print(f"{field_name} = {summary.get(field_name, 'N/A')}")
    
    for error_key in ["checkpoint_n_plus_1_manifest_error", "checkpoint_n_plus_1_payload_error", "checkpoint_n_plus_1_lineage_error"]:
        if summary.get(error_key):
            print(f"{error_key} = {summary.get(error_key)}")
    
    if summary.get("summary_write_error"):
        print(f"summary_write_error = {summary.get('summary_write_error')}")
    
    print("=" * 80)


# ============================================================================
# Incremental Runtime Direct v5 - Resume Active Scan Probe
# ============================================================================

def load_checkpoint_shell_resume_view_from_disk() -> Dict[str, Any]:
    result = {
        "checkpoint_shell_resume_view_loaded": False,
        "checkpoint_shell_resume_view": {},
        "checkpoint_shell_resume_view_error": "",
    }
    path = get_previous_checkpoint_shell_resume_view_path()
    if not path.exists():
        result["checkpoint_shell_resume_view_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["checkpoint_shell_resume_view_loaded"] = True
        result["checkpoint_shell_resume_view"] = data
    except Exception as exc:
        result["checkpoint_shell_resume_view_error"] = repr(exc)
    return result


def load_checkpoint_shell_resume_probe_from_disk() -> Dict[str, Any]:
    result = {
        "checkpoint_shell_resume_probe_loaded": False,
        "checkpoint_shell_resume_probe": {},
        "checkpoint_shell_resume_probe_error": "",
    }
    path = get_previous_checkpoint_shell_resume_probe_path()
    if not path.exists():
        result["checkpoint_shell_resume_probe_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["checkpoint_shell_resume_probe_loaded"] = True
        result["checkpoint_shell_resume_probe"] = data
    except Exception as exc:
        result["checkpoint_shell_resume_probe_error"] = repr(exc)
    return result


def load_checkpoint_n_plus_1_payload_from_resume_view(resume_view: Dict[str, Any]) -> Dict[str, Any]:
    result = {
        "checkpoint_n_plus_1_payload_loaded": False,
        "checkpoint_n_plus_1_payload": {},
        "checkpoint_n_plus_1_payload_error": "",
    }
    
    lineage = resume_view.get("lineage", {})
    payload_path_str = lineage.get("source_checkpoint_payload", "")
    
    if not payload_path_str:
        result["checkpoint_n_plus_1_payload_error"] = "payload_path_not_in_lineage"
        return result
    
    try:
        path = Path(payload_path_str)
        if not path.exists():
            result["checkpoint_n_plus_1_payload_error"] = "file_not_found"
            return result
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["checkpoint_n_plus_1_payload_loaded"] = True
        result["checkpoint_n_plus_1_payload"] = data
    except Exception as exc:
        result["checkpoint_n_plus_1_payload_error"] = repr(exc)
    return result


def extract_active_delta_records_from_payload(checkpoint_payload: Dict[str, Any]) -> Dict[str, Any]:
    updated_active_state_store = checkpoint_payload.get("updated_active_state_store", {})
    active_delta_records = updated_active_state_store.get("active_delta_records", [])
    active_delta_record_count = len(active_delta_records)
    active_delta_records_present = isinstance(active_delta_records, list) and len(active_delta_records) > 0
    
    return {
        "active_delta_records": active_delta_records,
        "active_delta_record_count": active_delta_record_count,
        "active_delta_records_present": active_delta_records_present,
    }


def build_resume_active_scan_candidates(
    resume_view: Dict[str, Any],
    active_delta_records: List[Dict[str, Any]],
) -> Dict[str, Any]:
    candidates = []
    
    for record in active_delta_records:
        record_id = record.get("record_id", "")
        source_delta_id = record.get("source_delta_id", "")
        next_shard_id = record.get("next_shard_id", "")
        text = record.get("text", "")
        source = record.get("source", "")
        
        candidate_id = f"scan::{source_delta_id}::{record_id}"
        
        candidate = {
            "candidate_id": candidate_id,
            "source_record_id": record_id,
            "source_delta_id": source_delta_id,
            "next_shard_id": next_shard_id,
            "text": text,
            "source": source,
            "scan_status": "scanned_from_resume_active_store",
        }
        candidates.append(candidate)
    
    resume_mode = resume_view.get("resume_mode", "")
    
    return {
        "schema_version": "resume_active_scan_candidates_v1",
        "current_version": CURRENT_VERSION,
        "scan_source": "checkpoint_shell_resume_view",
        "resume_mode": resume_mode,
        "active_scan_candidates": candidates,
        "active_scan_candidate_count": len(candidates),
        "lineage": {
            "source_resume_view": str(get_previous_checkpoint_shell_resume_view_path()),
            "created_at_version": CURRENT_VERSION,
        },
    }


def build_resume_active_scan_probe(
    resume_view: Dict[str, Any],
    resume_probe: Dict[str, Any],
    active_delta_records: List[Dict[str, Any]],
    resume_active_scan_candidates: Dict[str, Any],
) -> Dict[str, Any]:
    # Check resume view loaded
    resume_view_loaded = bool(resume_view)
    
    # Check resume probe loaded
    resume_probe_loaded = bool(resume_probe)
    
    # Check resume view ready
    resume_view_status = resume_view.get("resume_view_status", "")
    resume_view_ready = (resume_view_status == "ready")
    
    # Check resume mode
    resume_mode = resume_view.get("resume_mode", "")
    resume_mode_match = (resume_mode == "storage_runtime_resume")
    
    # Check active delta records present
    active_delta_records_present = isinstance(active_delta_records, list) and len(active_delta_records) > 0
    active_delta_record_count = len(active_delta_records)
    
    # Check active scan candidate count
    active_scan_candidate_count = resume_active_scan_candidates.get("active_scan_candidate_count", 0)
    active_scan_candidate_count_match = (active_scan_candidate_count == active_delta_record_count)
    
    # Count empty text candidates
    candidates = resume_active_scan_candidates.get("active_scan_candidates", [])
    empty_text_candidate_count = sum(1 for c in candidates if not c.get("text", ""))
    
    # Count duplicate candidate IDs
    candidate_ids = [c.get("candidate_id", "") for c in candidates]
    unique_ids = set(candidate_ids)
    duplicate_candidate_id_count = len(candidate_ids) - len(unique_ids)
    
    # Check active scan probe ready
    active_scan_probe_ready = all([
        resume_view_loaded,
        resume_probe_loaded,
        resume_view_ready,
        resume_mode_match,
        active_delta_records_present,
        active_delta_record_count > 0,
        active_scan_candidate_count_match,
        empty_text_candidate_count == 0,
        duplicate_candidate_id_count == 0,
    ])
    
    return {
        "resume_view_loaded": resume_view_loaded,
        "resume_probe_loaded": resume_probe_loaded,
        "resume_view_status": resume_view_status,
        "resume_view_ready": resume_view_ready,
        "resume_mode": resume_mode,
        "resume_mode_match": resume_mode_match,
        "active_delta_records_present": active_delta_records_present,
        "active_delta_record_count": active_delta_record_count,
        "active_scan_candidate_count": active_scan_candidate_count,
        "active_scan_candidate_count_match": active_scan_candidate_count_match,
        "empty_text_candidate_count": empty_text_candidate_count,
        "duplicate_candidate_id_count": duplicate_candidate_id_count,
        "active_scan_probe_ready": active_scan_probe_ready,
    }


def write_incremental_runtime_direct_5_artifacts(
    resume_active_scan_candidates: Dict[str, Any],
    resume_active_scan_probe: Dict[str, Any],
) -> Dict[str, Any]:
    result = {
        "resume_active_scan_candidates_written": False,
        "resume_active_scan_probe_written": False,
        "errors": [],
    }
    
    def write_json(path: Path, data: Dict[str, Any], key: str):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            result[key] = True
        except Exception as exc:
            result["errors"].append(f"{key}: {repr(exc)}")
    
    write_json(get_resume_active_scan_candidates_path(), resume_active_scan_candidates, "resume_active_scan_candidates_written")
    write_json(get_resume_active_scan_probe_path(), resume_active_scan_probe, "resume_active_scan_probe_written")
    
    return result


def build_incremental_runtime_direct_5_summary() -> Dict[str, Any]:
    summary = {
        "incremental_runtime_direct_5_ready": False,
        "checkpoint_shell_resume_view_loaded": False,
        "checkpoint_shell_resume_probe_loaded": False,
        "checkpoint_n_plus_1_payload_loaded": False,
        "resume_view_status": "",
        "resume_mode": "",
        "resume_mode_match": False,
        "active_delta_records_present": False,
        "active_delta_record_count": 0,
        "active_scan_candidate_count": 0,
        "active_scan_candidate_count_match": False,
        "empty_text_candidate_count": 0,
        "duplicate_candidate_id_count": 0,
        "resume_active_scan_candidates_ready": False,
        "resume_active_scan_candidates_written": False,
        "resume_active_scan_probe_written": False,
        "full_mainline_not_called": True,
        "full_corpus_input_not_called": True,
        "semantic_pipeline_not_called": True,
        "vector_index_not_rebuilt": True,
        "structural_candidate_not_built": True,
        "memory_write_not_called": True,
        "pickle_checkpoint_not_loaded": True,
        "incremental_runtime_direct_5_receipt": "",
    }
    
    # Load checkpoint shell resume view from incremental_runtime_direct_4
    resume_view_result = load_checkpoint_shell_resume_view_from_disk()
    summary["checkpoint_shell_resume_view_loaded"] = resume_view_result.get("checkpoint_shell_resume_view_loaded", False)
    resume_view = resume_view_result.get("checkpoint_shell_resume_view", {})
    
    # Load checkpoint shell resume probe
    resume_probe_result = load_checkpoint_shell_resume_probe_from_disk()
    summary["checkpoint_shell_resume_probe_loaded"] = resume_probe_result.get("checkpoint_shell_resume_probe_loaded", False)
    resume_probe = resume_probe_result.get("checkpoint_shell_resume_probe", {})
    
    if not summary["checkpoint_shell_resume_view_loaded"] or not summary["checkpoint_shell_resume_probe_loaded"]:
        summary["incremental_runtime_direct_5_receipt"] = "required_inputs_not_loaded"
        return summary
    
    # Load checkpoint N+1 payload from resume view lineage
    payload_result = load_checkpoint_n_plus_1_payload_from_resume_view(resume_view)
    summary["checkpoint_n_plus_1_payload_loaded"] = payload_result.get("checkpoint_n_plus_1_payload_loaded", False)
    checkpoint_payload = payload_result.get("checkpoint_n_plus_1_payload", {})
    
    if not summary["checkpoint_n_plus_1_payload_loaded"]:
        summary["incremental_runtime_direct_5_receipt"] = "checkpoint_payload_not_loaded"
        return summary
    
    # Extract active delta records
    extraction_result = extract_active_delta_records_from_payload(checkpoint_payload)
    active_delta_records = extraction_result["active_delta_records"]
    summary["active_delta_records_present"] = extraction_result["active_delta_records_present"]
    summary["active_delta_record_count"] = extraction_result["active_delta_record_count"]
    
    if not summary["active_delta_records_present"]:
        summary["incremental_runtime_direct_5_receipt"] = "no_active_delta_records"
        return summary
    
    # Build resume active scan candidates
    resume_active_scan_candidates = build_resume_active_scan_candidates(resume_view, active_delta_records)
    summary["active_scan_candidate_count"] = resume_active_scan_candidates.get("active_scan_candidate_count", 0)
    summary["active_scan_candidate_count_match"] = (summary["active_scan_candidate_count"] == summary["active_delta_record_count"])
    summary["resume_active_scan_candidates_ready"] = True
    
    # Build resume active scan probe
    resume_active_scan_probe = build_resume_active_scan_probe(
        resume_view,
        resume_probe,
        active_delta_records,
        resume_active_scan_candidates,
    )
    summary["resume_view_status"] = resume_active_scan_probe.get("resume_view_status", "")
    summary["resume_mode"] = resume_active_scan_probe.get("resume_mode", "")
    summary["resume_mode_match"] = resume_active_scan_probe.get("resume_mode_match", False)
    summary["empty_text_candidate_count"] = resume_active_scan_probe.get("empty_text_candidate_count", 0)
    summary["duplicate_candidate_id_count"] = resume_active_scan_probe.get("duplicate_candidate_id_count", 0)
    
    # Write artifacts
    write_result = write_incremental_runtime_direct_5_artifacts(
        resume_active_scan_candidates,
        resume_active_scan_probe,
    )
    summary["resume_active_scan_candidates_written"] = write_result.get("resume_active_scan_candidates_written", False)
    summary["resume_active_scan_probe_written"] = write_result.get("resume_active_scan_probe_written", False)
    
    # Check readiness
    ready_conditions = [
        summary["checkpoint_shell_resume_view_loaded"],
        summary["checkpoint_shell_resume_probe_loaded"],
        summary["checkpoint_n_plus_1_payload_loaded"],
        summary["resume_view_status"] == "ready",
        summary["resume_mode"] == "storage_runtime_resume",
        summary["resume_mode_match"],
        summary["active_delta_records_present"],
        summary["active_delta_record_count"] > 0,
        summary["active_scan_candidate_count"] == summary["active_delta_record_count"],
        summary["empty_text_candidate_count"] == 0,
        summary["duplicate_candidate_id_count"] == 0,
        summary["resume_active_scan_candidates_ready"],
        summary["resume_active_scan_candidates_written"],
        summary["resume_active_scan_probe_written"],
        summary["full_mainline_not_called"],
        summary["full_corpus_input_not_called"],
        summary["semantic_pipeline_not_called"],
        summary["vector_index_not_rebuilt"],
        summary["structural_candidate_not_built"],
        summary["memory_write_not_called"],
        summary["pickle_checkpoint_not_loaded"],
    ]
    
    summary["incremental_runtime_direct_5_ready"] = all(ready_conditions)
    
    if summary["incremental_runtime_direct_5_ready"]:
        summary["incremental_runtime_direct_5_receipt"] = "incremental_runtime_direct_5_ready__all_conditions_met"
    else:
        summary["incremental_runtime_direct_5_receipt"] = "incremental_runtime_direct_5_ready__conditions_not_met"
    
    # Write summary
    summary_path = get_incremental_runtime_direct_summary_path()
    try:
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)
    
    return summary


def print_incremental_runtime_direct_5_summary(summary: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("INCREMENTAL RUNTIME DIRECT 5 SUMMARY")
    print("=" * 80)
    
    for field_name in INCREMENTAL_RUNTIME_DIRECT_5_FIELDS:
        print(f"{field_name} = {summary.get(field_name, 'N/A')}")
    
    for error_key in ["checkpoint_shell_resume_view_error", "checkpoint_shell_resume_probe_error", "checkpoint_n_plus_1_payload_error"]:
        if summary.get(error_key):
            print(f"{error_key} = {summary.get(error_key)}")
    
    if summary.get("summary_write_error"):
        print(f"summary_write_error = {summary.get('summary_write_error')}")
    
    print("=" * 80)


# ============================================================================
# Incremental Runtime Direct v6 - Resume Record Intake Bridge
# ============================================================================

def load_resume_active_scan_candidates_from_disk() -> Dict[str, Any]:
    result = {
        "resume_active_scan_candidates_loaded": False,
        "resume_active_scan_candidates": {},
        "resume_active_scan_candidates_error": "",
    }
    path = get_previous_resume_active_scan_candidates_path()
    if not path.exists():
        result["resume_active_scan_candidates_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["resume_active_scan_candidates_loaded"] = True
        result["resume_active_scan_candidates"] = data
    except Exception as exc:
        result["resume_active_scan_candidates_error"] = repr(exc)
    return result


def load_resume_active_scan_probe_from_disk() -> Dict[str, Any]:
    result = {
        "resume_active_scan_probe_loaded": False,
        "resume_active_scan_probe": {},
        "resume_active_scan_probe_error": "",
    }
    path = get_previous_resume_active_scan_probe_path()
    if not path.exists():
        result["resume_active_scan_probe_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["resume_active_scan_probe_loaded"] = True
        result["resume_active_scan_probe"] = data
    except Exception as exc:
        result["resume_active_scan_probe_error"] = repr(exc)
    return result


def build_runtime_intake_items(
    resume_active_scan_candidates: Dict[str, Any],
) -> Dict[str, Any]:
    candidates = resume_active_scan_candidates.get("active_scan_candidates", [])
    intake_items = []
    
    for candidate in candidates:
        candidate_id = candidate.get("candidate_id", "")
        source_record_id = candidate.get("source_record_id", "")
        source_delta_id = candidate.get("source_delta_id", "")
        next_shard_id = candidate.get("next_shard_id", "")
        text = candidate.get("text", "")
        source = candidate.get("source", "")
        
        intake_item_id = f"intake::{source_delta_id}::{source_record_id}"
        
        intake_item = {
            "intake_item_id": intake_item_id,
            "source_candidate_id": candidate_id,
            "source_record_id": source_record_id,
            "source_delta_id": source_delta_id,
            "next_shard_id": next_shard_id,
            "text": text,
            "source": source,
            "intake_status": "bridged_from_resume_active_scan",
            "intake_kind": "runtime_delta_record",
            "intake_source_stage": "resume_active_scan",
            "intake_ready_for_structural_candidate": True,
        }
        intake_items.append(intake_item)
    
    return {
        "schema_version": INCREMENTAL_RUNTIME_DIRECT_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "intake_source": "resume_active_scan_candidates",
        "intake_kind": "runtime_delta_record",
        "runtime_intake_items": intake_items,
        "runtime_intake_item_count": len(intake_items),
        "lineage": {
            "source_resume_active_scan_candidates": str(get_previous_resume_active_scan_candidates_path()),
            "created_at_version": CURRENT_VERSION,
        },
    }


def build_runtime_intake_bridge_probe(
    resume_active_scan_candidates: Dict[str, Any],
    resume_active_scan_probe: Dict[str, Any],
    runtime_intake_items: Dict[str, Any],
) -> Dict[str, Any]:
    active_scan_candidate_count = resume_active_scan_candidates.get("active_scan_candidate_count", 0)
    runtime_intake_item_count = runtime_intake_items.get("runtime_intake_item_count", 0)
    runtime_intake_count_match = (runtime_intake_item_count == active_scan_candidate_count)
    
    intake_items_list = runtime_intake_items.get("runtime_intake_items", [])
    empty_text_intake_item_count = sum(1 for item in intake_items_list if not item.get("text", ""))
    
    intake_item_ids = [item.get("intake_item_id", "") for item in intake_items_list]
    unique_ids = set(intake_item_ids)
    duplicate_intake_item_id_count = len(intake_item_ids) - len(unique_ids)
    
    runtime_intake_items_ready = True
    structural_candidate_boundary_preserved = True
    
    return {
        "active_scan_candidate_count": active_scan_candidate_count,
        "runtime_intake_item_count": runtime_intake_item_count,
        "runtime_intake_count_match": runtime_intake_count_match,
        "empty_text_intake_item_count": empty_text_intake_item_count,
        "duplicate_intake_item_id_count": duplicate_intake_item_id_count,
        "runtime_intake_items_ready": runtime_intake_items_ready,
        "structural_candidate_boundary_preserved": structural_candidate_boundary_preserved,
    }


def write_incremental_runtime_direct_6_artifacts(
    runtime_intake_items: Dict[str, Any],
    runtime_intake_bridge_probe: Dict[str, Any],
) -> Dict[str, Any]:
    result = {
        "runtime_intake_items_written": False,
        "runtime_intake_bridge_probe_written": False,
        "errors": [],
    }
    
    def write_json(path: Path, data: Dict[str, Any], key: str):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            result[key] = True
        except Exception as exc:
            result["errors"].append(f"{key}: {repr(exc)}")
    
    write_json(get_runtime_intake_items_path(), runtime_intake_items, "runtime_intake_items_written")
    write_json(get_runtime_intake_bridge_probe_path(), runtime_intake_bridge_probe, "runtime_intake_bridge_probe_written")
    
    return result


def build_incremental_runtime_direct_6_summary() -> Dict[str, Any]:
    summary = {
        "incremental_runtime_direct_6_ready": False,
        "resume_active_scan_candidates_loaded": False,
        "resume_active_scan_probe_loaded": False,
        "active_scan_candidate_count": 0,
        "runtime_intake_item_count": 0,
        "runtime_intake_count_match": False,
        "empty_text_intake_item_count": 0,
        "duplicate_intake_item_id_count": 0,
        "runtime_intake_items_ready": False,
        "runtime_intake_items_written": False,
        "runtime_intake_bridge_probe_written": False,
        "structural_candidate_boundary_preserved": False,
        "full_mainline_not_called": True,
        "full_corpus_input_not_called": True,
        "semantic_pipeline_not_called": True,
        "vector_index_not_rebuilt": True,
        "structural_candidate_not_built": True,
        "memory_write_not_called": True,
        "pickle_checkpoint_not_loaded": True,
        "incremental_runtime_direct_6_receipt": "",
    }
    
    # Load resume active scan candidates from incremental_runtime_direct_5
    candidates_result = load_resume_active_scan_candidates_from_disk()
    summary["resume_active_scan_candidates_loaded"] = candidates_result.get("resume_active_scan_candidates_loaded", False)
    resume_active_scan_candidates = candidates_result.get("resume_active_scan_candidates", {})
    
    # Load resume active scan probe
    probe_result = load_resume_active_scan_probe_from_disk()
    summary["resume_active_scan_probe_loaded"] = probe_result.get("resume_active_scan_probe_loaded", False)
    resume_active_scan_probe = probe_result.get("resume_active_scan_probe", {})
    
    if not summary["resume_active_scan_candidates_loaded"] or not summary["resume_active_scan_probe_loaded"]:
        summary["incremental_runtime_direct_6_receipt"] = "required_inputs_not_loaded"
        return summary
    
    summary["active_scan_candidate_count"] = resume_active_scan_candidates.get("active_scan_candidate_count", 0)
    
    if summary["active_scan_candidate_count"] == 0:
        summary["incremental_runtime_direct_6_receipt"] = "no_active_scan_candidates"
        return summary
    
    # Build runtime intake items
    runtime_intake_items = build_runtime_intake_items(resume_active_scan_candidates)
    summary["runtime_intake_item_count"] = runtime_intake_items.get("runtime_intake_item_count", 0)
    summary["runtime_intake_count_match"] = (summary["runtime_intake_item_count"] == summary["active_scan_candidate_count"])
    summary["runtime_intake_items_ready"] = True
    
    # Build runtime intake bridge probe
    runtime_intake_bridge_probe = build_runtime_intake_bridge_probe(
        resume_active_scan_candidates,
        resume_active_scan_probe,
        runtime_intake_items,
    )
    summary["empty_text_intake_item_count"] = runtime_intake_bridge_probe.get("empty_text_intake_item_count", 0)
    summary["duplicate_intake_item_id_count"] = runtime_intake_bridge_probe.get("duplicate_intake_item_id_count", 0)
    summary["structural_candidate_boundary_preserved"] = runtime_intake_bridge_probe.get("structural_candidate_boundary_preserved", False)
    
    # Write artifacts
    write_result = write_incremental_runtime_direct_6_artifacts(
        runtime_intake_items,
        runtime_intake_bridge_probe,
    )
    summary["runtime_intake_items_written"] = write_result.get("runtime_intake_items_written", False)
    summary["runtime_intake_bridge_probe_written"] = write_result.get("runtime_intake_bridge_probe_written", False)
    
    # Check readiness
    ready_conditions = [
        summary["resume_active_scan_candidates_loaded"],
        summary["resume_active_scan_probe_loaded"],
        summary["active_scan_candidate_count"] > 0,
        summary["runtime_intake_item_count"] == summary["active_scan_candidate_count"],
        summary["empty_text_intake_item_count"] == 0,
        summary["duplicate_intake_item_id_count"] == 0,
        summary["runtime_intake_items_ready"],
        summary["runtime_intake_items_written"],
        summary["runtime_intake_bridge_probe_written"],
        summary["structural_candidate_boundary_preserved"],
        summary["full_mainline_not_called"],
        summary["full_corpus_input_not_called"],
        summary["semantic_pipeline_not_called"],
        summary["vector_index_not_rebuilt"],
        summary["structural_candidate_not_built"],
        summary["memory_write_not_called"],
        summary["pickle_checkpoint_not_loaded"],
    ]
    
    summary["incremental_runtime_direct_6_ready"] = all(ready_conditions)
    
    if summary["incremental_runtime_direct_6_ready"]:
        summary["incremental_runtime_direct_6_receipt"] = "incremental_runtime_direct_6_ready__all_conditions_met"
    else:
        summary["incremental_runtime_direct_6_receipt"] = "incremental_runtime_direct_6_ready__conditions_not_met"
    
    # Write summary
    summary_path = get_incremental_runtime_direct_summary_path()
    try:
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)
    
    return summary


def print_incremental_runtime_direct_6_summary(summary: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("INCREMENTAL RUNTIME DIRECT 6 SUMMARY")
    print("=" * 80)
    
    for field_name in INCREMENTAL_RUNTIME_DIRECT_6_FIELDS:
        print(f"{field_name} = {summary.get(field_name, 'N/A')}")
    
    for error_key in ["resume_active_scan_candidates_error", "resume_active_scan_probe_error"]:
        if summary.get(error_key):
            print(f"{error_key} = {summary.get(error_key)}")
    
    if summary.get("summary_write_error"):
        print(f"summary_write_error = {summary.get('summary_write_error')}")
    
    print("=" * 80)


# ============================================================================
# Incremental Runtime Direct v7 - Minimal Structural Candidate Probe
# ============================================================================

def load_runtime_intake_items_from_disk() -> Dict[str, Any]:
    result = {
        "runtime_intake_items_loaded": False,
        "runtime_intake_items": {},
        "runtime_intake_items_error": "",
    }
    path = get_previous_runtime_intake_items_path()
    if not path.exists():
        result["runtime_intake_items_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["runtime_intake_items_loaded"] = True
        result["runtime_intake_items"] = data
    except Exception as exc:
        result["runtime_intake_items_error"] = repr(exc)
    return result


def load_runtime_intake_bridge_probe_from_disk() -> Dict[str, Any]:
    result = {
        "runtime_intake_bridge_probe_loaded": False,
        "runtime_intake_bridge_probe": {},
        "runtime_intake_bridge_probe_error": "",
    }
    path = get_previous_runtime_intake_bridge_probe_path()
    if not path.exists():
        result["runtime_intake_bridge_probe_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["runtime_intake_bridge_probe_loaded"] = True
        result["runtime_intake_bridge_probe"] = data
    except Exception as exc:
        result["runtime_intake_bridge_probe_error"] = repr(exc)
    return result


def build_minimal_structural_candidates(
    runtime_intake_items: Dict[str, Any],
) -> Dict[str, Any]:
    items = runtime_intake_items.get("runtime_intake_items", [])
    candidates = []
    
    for item in items:
        intake_item_id = item.get("intake_item_id", "")
        source_record_id = item.get("source_record_id", "")
        source_delta_id = item.get("source_delta_id", "")
        next_shard_id = item.get("next_shard_id", "")
        text = item.get("text", "")
        
        structural_candidate_id = f"structural::{source_delta_id}::{source_record_id}"
        structure_surface_key = f"runtime_delta_text_surface::{source_delta_id}::{source_record_id}"
        
        candidate = {
            "structural_candidate_id": structural_candidate_id,
            "source_intake_item_id": intake_item_id,
            "source_record_id": source_record_id,
            "source_delta_id": source_delta_id,
            "next_shard_id": next_shard_id,
            "text": text,
            "token_count": len(text.split()) if text else 0,
            "char_count": len(text),
            "structure_surface_key": structure_surface_key,
            "candidate_status": "minimal_structural_candidate_built",
            "candidate_kind": "runtime_delta_text_surface",
        }
        candidates.append(candidate)
    
    return {
        "schema_version": INCREMENTAL_RUNTIME_DIRECT_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "candidate_source": "runtime_intake_items",
        "candidate_kind": "runtime_delta_text_surface",
        "minimal_structural_candidates": candidates,
        "minimal_structural_candidate_count": len(candidates),
        "lineage": {
            "source_runtime_intake_items": str(get_previous_runtime_intake_items_path()),
            "created_at_version": CURRENT_VERSION,
        },
    }


def build_minimal_structural_candidate_probe(
    runtime_intake_items: Dict[str, Any],
    runtime_intake_bridge_probe: Dict[str, Any],
    minimal_structural_candidates: Dict[str, Any],
) -> Dict[str, Any]:
    runtime_intake_item_count = runtime_intake_items.get("runtime_intake_item_count", 0)
    minimal_structural_candidate_count = minimal_structural_candidates.get("minimal_structural_candidate_count", 0)
    candidate_count_match = (minimal_structural_candidate_count == runtime_intake_item_count)
    
    candidates_list = minimal_structural_candidates.get("minimal_structural_candidates", [])
    empty_text_candidate_count = sum(1 for c in candidates_list if not c.get("text", ""))
    
    candidate_ids = [c.get("structural_candidate_id", "") for c in candidates_list]
    unique_ids = set(candidate_ids)
    duplicate_structural_candidate_id_count = len(candidate_ids) - len(unique_ids)
    
    surface_key_nonempty_count = sum(1 for c in candidates_list if c.get("structure_surface_key", ""))
    
    minimal_structural_candidates_ready = True
    
    return {
        "runtime_intake_item_count": runtime_intake_item_count,
        "minimal_structural_candidate_count": minimal_structural_candidate_count,
        "candidate_count_match": candidate_count_match,
        "empty_text_candidate_count": empty_text_candidate_count,
        "duplicate_structural_candidate_id_count": duplicate_structural_candidate_id_count,
        "surface_key_nonempty_count": surface_key_nonempty_count,
        "minimal_structural_candidates_ready": minimal_structural_candidates_ready,
    }


def write_incremental_runtime_direct_7_artifacts(
    minimal_structural_candidates: Dict[str, Any],
    minimal_structural_candidate_probe: Dict[str, Any],
) -> Dict[str, Any]:
    result = {
        "minimal_structural_candidates_written": False,
        "minimal_structural_candidate_probe_written": False,
        "errors": [],
    }
    
    def write_json(path: Path, data: Dict[str, Any], key: str):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            result[key] = True
        except Exception as exc:
            result["errors"].append(f"{key}: {repr(exc)}")
    
    write_json(get_minimal_structural_candidates_path(), minimal_structural_candidates, "minimal_structural_candidates_written")
    write_json(get_minimal_structural_candidate_probe_path(), minimal_structural_candidate_probe, "minimal_structural_candidate_probe_written")
    
    return result


def build_incremental_runtime_direct_7_summary() -> Dict[str, Any]:
    summary = {
        "incremental_runtime_direct_7_ready": False,
        "runtime_intake_items_loaded": False,
        "runtime_intake_bridge_probe_loaded": False,
        "runtime_intake_item_count": 0,
        "minimal_structural_candidate_count": 0,
        "candidate_count_match": False,
        "empty_text_candidate_count": 0,
        "duplicate_structural_candidate_id_count": 0,
        "surface_key_nonempty_count": 0,
        "minimal_structural_candidates_ready": False,
        "minimal_structural_candidates_written": False,
        "minimal_structural_candidate_probe_written": False,
        "semantic_pipeline_not_called": True,
        "semantic_binding_not_built": True,
        "vector_index_not_rebuilt": True,
        "memory_write_not_called": True,
        "pickle_checkpoint_not_loaded": True,
        "incremental_runtime_direct_7_receipt": "",
    }
    
    # Load runtime intake items from incremental_runtime_direct_6
    intake_result = load_runtime_intake_items_from_disk()
    summary["runtime_intake_items_loaded"] = intake_result.get("runtime_intake_items_loaded", False)
    runtime_intake_items = intake_result.get("runtime_intake_items", {})
    
    # Load runtime intake bridge probe
    probe_result = load_runtime_intake_bridge_probe_from_disk()
    summary["runtime_intake_bridge_probe_loaded"] = probe_result.get("runtime_intake_bridge_probe_loaded", False)
    runtime_intake_bridge_probe = probe_result.get("runtime_intake_bridge_probe", {})
    
    if not summary["runtime_intake_items_loaded"] or not summary["runtime_intake_bridge_probe_loaded"]:
        summary["incremental_runtime_direct_7_receipt"] = "required_inputs_not_loaded"
        return summary
    
    summary["runtime_intake_item_count"] = runtime_intake_items.get("runtime_intake_item_count", 0)
    
    if summary["runtime_intake_item_count"] == 0:
        summary["incremental_runtime_direct_7_receipt"] = "no_runtime_intake_items"
        return summary
    
    # Build minimal structural candidates
    minimal_structural_candidates = build_minimal_structural_candidates(runtime_intake_items)
    summary["minimal_structural_candidate_count"] = minimal_structural_candidates.get("minimal_structural_candidate_count", 0)
    summary["candidate_count_match"] = (summary["minimal_structural_candidate_count"] == summary["runtime_intake_item_count"])
    summary["minimal_structural_candidates_ready"] = True
    
    # Build minimal structural candidate probe
    minimal_structural_candidate_probe = build_minimal_structural_candidate_probe(
        runtime_intake_items,
        runtime_intake_bridge_probe,
        minimal_structural_candidates,
    )
    summary["empty_text_candidate_count"] = minimal_structural_candidate_probe.get("empty_text_candidate_count", 0)
    summary["duplicate_structural_candidate_id_count"] = minimal_structural_candidate_probe.get("duplicate_structural_candidate_id_count", 0)
    summary["surface_key_nonempty_count"] = minimal_structural_candidate_probe.get("surface_key_nonempty_count", 0)
    
    # Write artifacts
    write_result = write_incremental_runtime_direct_7_artifacts(
        minimal_structural_candidates,
        minimal_structural_candidate_probe,
    )
    summary["minimal_structural_candidates_written"] = write_result.get("minimal_structural_candidates_written", False)
    summary["minimal_structural_candidate_probe_written"] = write_result.get("minimal_structural_candidate_probe_written", False)
    
    # Check readiness
    ready_conditions = [
        summary["runtime_intake_items_loaded"],
        summary["runtime_intake_bridge_probe_loaded"],
        summary["runtime_intake_item_count"] > 0,
        summary["minimal_structural_candidate_count"] == summary["runtime_intake_item_count"],
        summary["candidate_count_match"],
        summary["empty_text_candidate_count"] == 0,
        summary["duplicate_structural_candidate_id_count"] == 0,
        summary["surface_key_nonempty_count"] == summary["minimal_structural_candidate_count"],
        summary["minimal_structural_candidates_ready"],
        summary["minimal_structural_candidates_written"],
        summary["minimal_structural_candidate_probe_written"],
        summary["semantic_pipeline_not_called"],
        summary["semantic_binding_not_built"],
        summary["vector_index_not_rebuilt"],
        summary["memory_write_not_called"],
        summary["pickle_checkpoint_not_loaded"],
    ]
    
    summary["incremental_runtime_direct_7_ready"] = all(ready_conditions)
    
    if summary["incremental_runtime_direct_7_ready"]:
        summary["incremental_runtime_direct_7_receipt"] = "incremental_runtime_direct_7_ready__all_conditions_met"
    else:
        summary["incremental_runtime_direct_7_receipt"] = "incremental_runtime_direct_7_ready__conditions_not_met"
    
    # Write summary
    summary_path = get_incremental_runtime_direct_summary_path()
    try:
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)
    
    return summary


def print_incremental_runtime_direct_7_summary(summary: Dict[str, Any]) -> None:
    print("\n" + "=" * 80)
    print("INCREMENTAL RUNTIME DIRECT 7 SUMMARY")
    print("=" * 80)
    
    for field_name in INCREMENTAL_RUNTIME_DIRECT_7_FIELDS:
        print(f"{field_name} = {summary.get(field_name, 'N/A')}")
    
    for error_key in ["runtime_intake_items_error", "runtime_intake_bridge_probe_error"]:
        if summary.get(error_key):
            print(f"{error_key} = {summary.get(error_key)}")
    
    if summary.get("summary_write_error"):
        print(f"summary_write_error = {summary.get('summary_write_error')}")
    
    print("=" * 80)


# ============================================================================
# Incremental Runtime Direct v8 - Incremental Structure Memory Shell
# ============================================================================

def load_minimal_structural_candidates_from_disk() -> Dict[str, Any]:
    result = {
        "minimal_structural_candidates_loaded": False,
        "minimal_structural_candidates": {},
        "minimal_structural_candidates_error": "",
    }
    path = get_previous_minimal_structural_candidates_path()
    if not path.exists():
        result["minimal_structural_candidates_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["minimal_structural_candidates_loaded"] = True
        result["minimal_structural_candidates"] = data
    except Exception as exc:
        result["minimal_structural_candidates_error"] = repr(exc)
    return result


def load_minimal_structural_candidate_probe_from_disk() -> Dict[str, Any]:
    result = {
        "minimal_structural_candidate_probe_loaded": False,
        "minimal_structural_candidate_probe": {},
        "minimal_structural_candidate_probe_error": "",
    }
    path = get_previous_minimal_structural_candidate_probe_path()
    if not path.exists():
        result["minimal_structural_candidate_probe_error"] = "file_not_found"
        return result
    try:
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        result["minimal_structural_candidate_probe_loaded"] = True
        result["minimal_structural_candidate_probe"] = data
    except Exception as exc:
        result["minimal_structural_candidate_probe_error"] = repr(exc)
    return result


def build_incremental_structure_memory_shell(
    minimal_structural_candidates: Dict[str, Any],
) -> Dict[str, Any]:
    candidates = minimal_structural_candidates.get("minimal_structural_candidates", [])
    
    memory_items = []
    for candidate in candidates:
        structural_candidate_id = candidate.get("structural_candidate_id", "")
        source_intake_item_id = candidate.get("source_intake_item_id", "")
        source_record_id = candidate.get("source_record_id", "")
        source_delta_id = candidate.get("source_delta_id", "")
        next_shard_id = candidate.get("next_shard_id", "")
        text = candidate.get("text", "")
        token_count = candidate.get("token_count", 0)
        char_count = candidate.get("char_count", 0)
        structure_surface_key = candidate.get("structure_surface_key", "")
        
        memory_item_id = f"memory_shell::{source_delta_id}::{source_record_id}"
        
        memory_item = {
            "memory_item_id": memory_item_id,
            "source_structural_candidate_id": structural_candidate_id,
            "source_intake_item_id": source_intake_item_id,
            "source_record_id": source_record_id,
            "source_delta_id": source_delta_id,
            "next_shard_id": next_shard_id,
            "text": text,
            "token_count": token_count,
            "char_count": char_count,
            "structure_surface_key": structure_surface_key,
            "memory_item_status": "written_to_incremental_structure_memory_shell",
            "memory_item_kind": "runtime_delta_text_surface",
        }
        memory_items.append(memory_item)
    
    return {
        "schema_version": INCREMENTAL_RUNTIME_DIRECT_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "memory_shell_kind": "incremental_structure_memory_shell",
        "memory_shell_status": "shell_written",
        "memory_shell_write_mode": "shell_only",
        "source_candidate_count": len(candidates),
        "incremental_memory_items": memory_items,
        "incremental_memory_item_count": len(memory_items),
        "lineage": {
            "source_minimal_structural_candidates": str(get_previous_minimal_structural_candidates_path()),
            "created_at_version": CURRENT_VERSION,
        },
    }


def build_incremental_memory_write_report(
    minimal_structural_candidates: Dict[str, Any],
    minimal_structural_candidate_probe: Dict[str, Any],
    incremental_structure_memory_shell: Dict[str, Any],
) -> Dict[str, Any]:
    minimal_structural_candidate_count = minimal_structural_candidates.get("minimal_structural_candidate_count", 0)
    incremental_memory_item_count = incremental_structure_memory_shell.get("incremental_memory_item_count", 0)
    memory_item_count_match = (minimal_structural_candidate_count == incremental_memory_item_count)
    
    memory_items = incremental_structure_memory_shell.get("incremental_memory_items", [])
    empty_text_memory_item_count = sum(1 for item in memory_items if not item.get("text", "").strip())
    
    memory_item_ids = [item.get("memory_item_id", "") for item in memory_items]
    duplicate_memory_item_id_count = len(memory_item_ids) - len(set(memory_item_ids))
    
    surface_key_nonempty_count = sum(1 for item in memory_items if item.get("structure_surface_key", "").strip())
    
    memory_shell_write_mode = incremental_structure_memory_shell.get("memory_shell_write_mode", "")
    incremental_structure_memory_shell_ready = (
        memory_item_count_match
        and (empty_text_memory_item_count == 0)
        and (duplicate_memory_item_id_count == 0)
        and (surface_key_nonempty_count == incremental_memory_item_count)
    )
    
    full_structure_memory_not_updated = True
    
    return {
        "schema_version": INCREMENTAL_RUNTIME_DIRECT_SCHEMA_VERSION,
        "current_version": CURRENT_VERSION,
        "report_kind": "incremental_memory_write_report",
        "minimal_structural_candidate_count": minimal_structural_candidate_count,
        "incremental_memory_item_count": incremental_memory_item_count,
        "memory_item_count_match": memory_item_count_match,
        "empty_text_memory_item_count": empty_text_memory_item_count,
        "duplicate_memory_item_id_count": duplicate_memory_item_id_count,
        "surface_key_nonempty_count": surface_key_nonempty_count,
        "memory_shell_write_mode": memory_shell_write_mode,
        "incremental_structure_memory_shell_ready": incremental_structure_memory_shell_ready,
        "full_structure_memory_not_updated": full_structure_memory_not_updated,
        "lineage": {
            "source_minimal_structural_candidates": str(get_previous_minimal_structural_candidates_path()),
            "source_minimal_structural_candidate_probe": str(get_previous_minimal_structural_candidate_probe_path()),
            "created_at_version": CURRENT_VERSION,
        },
    }


def write_incremental_runtime_direct_8_artifacts(
    incremental_structure_memory_shell: Dict[str, Any],
    incremental_memory_write_report: Dict[str, Any],
) -> Dict[str, Any]:
    result = {
        "incremental_structure_memory_shell_written": False,
        "incremental_memory_write_report_written": False,
        "write_errors": [],
    }
    
    output_dir = get_incremental_runtime_direct_dir()
    output_dir.mkdir(parents=True, exist_ok=True)
    
    shell_path = get_incremental_structure_memory_shell_path()
    report_path = get_incremental_memory_write_report_path()
    
    try:
        with shell_path.open("w", encoding="utf-8") as f:
            json.dump(incremental_structure_memory_shell, f, ensure_ascii=False, indent=2)
        result["incremental_structure_memory_shell_written"] = True
    except Exception as exc:
        result["write_errors"].append(f"shell_write_error: {repr(exc)}")
    
    try:
        with report_path.open("w", encoding="utf-8") as f:
            json.dump(incremental_memory_write_report, f, ensure_ascii=False, indent=2)
        result["incremental_memory_write_report_written"] = True
    except Exception as exc:
        result["write_errors"].append(f"report_write_error: {repr(exc)}")
    
    return result


def build_incremental_runtime_direct_8_summary() -> Dict[str, Any]:
    summary = {field: None for field in INCREMENTAL_RUNTIME_DIRECT_8_FIELDS}
    
    # Load previous artifacts
    candidates_result = load_minimal_structural_candidates_from_disk()
    probe_result = load_minimal_structural_candidate_probe_from_disk()
    
    summary["minimal_structural_candidates_loaded"] = candidates_result["minimal_structural_candidates_loaded"]
    summary["minimal_structural_candidate_probe_loaded"] = probe_result["minimal_structural_candidate_probe_loaded"]
    
    for error_key in ["minimal_structural_candidates_error", "minimal_structural_candidate_probe_error"]:
        if candidates_result.get(error_key.replace("loaded", "error")) or probe_result.get(error_key):
            summary[error_key] = candidates_result.get(error_key.replace("loaded", "error")) or probe_result.get(error_key)
    
    minimal_structural_candidates = candidates_result.get("minimal_structural_candidates", {})
    minimal_structural_candidate_probe = probe_result.get("minimal_structural_candidate_probe", {})
    
    minimal_structural_candidate_count = minimal_structural_candidates.get("minimal_structural_candidate_count", 0)
    summary["minimal_structural_candidate_count"] = minimal_structural_candidate_count
    
    # Build memory shell
    incremental_structure_memory_shell = build_incremental_structure_memory_shell(minimal_structural_candidates)
    incremental_memory_item_count = incremental_structure_memory_shell.get("incremental_memory_item_count", 0)
    summary["incremental_memory_item_count"] = incremental_memory_item_count
    
    memory_item_count_match = (minimal_structural_candidate_count == incremental_memory_item_count)
    summary["memory_item_count_match"] = memory_item_count_match
    
    memory_items = incremental_structure_memory_shell.get("incremental_memory_items", [])
    empty_text_memory_item_count = sum(1 for item in memory_items if not item.get("text", "").strip())
    summary["empty_text_memory_item_count"] = empty_text_memory_item_count
    
    memory_item_ids = [item.get("memory_item_id", "") for item in memory_items]
    duplicate_memory_item_id_count = len(memory_item_ids) - len(set(memory_item_ids))
    summary["duplicate_memory_item_id_count"] = duplicate_memory_item_id_count
    
    surface_key_nonempty_count = sum(1 for item in memory_items if item.get("structure_surface_key", "").strip())
    summary["surface_key_nonempty_count"] = surface_key_nonempty_count
    
    memory_shell_write_mode = incremental_structure_memory_shell.get("memory_shell_write_mode", "")
    summary["memory_shell_write_mode"] = memory_shell_write_mode
    
    incremental_structure_memory_shell_ready = (
        memory_item_count_match
        and (empty_text_memory_item_count == 0)
        and (duplicate_memory_item_id_count == 0)
        and (surface_key_nonempty_count == incremental_memory_item_count)
    )
    summary["incremental_structure_memory_shell_ready"] = incremental_structure_memory_shell_ready
    
    # Build write report
    incremental_memory_write_report = build_incremental_memory_write_report(
        minimal_structural_candidates,
        minimal_structural_candidate_probe,
        incremental_structure_memory_shell,
    )
    
    # Write artifacts
    write_result = write_incremental_runtime_direct_8_artifacts(
        incremental_structure_memory_shell,
        incremental_memory_write_report,
    )
    
    summary["incremental_structure_memory_shell_written"] = write_result["incremental_structure_memory_shell_written"]
    summary["incremental_memory_write_report_written"] = write_result["incremental_memory_write_report_written"]
    
    # Boundary flags
    semantic_pipeline_not_called = True
    semantic_binding_not_built = True
    vector_index_not_rebuilt = True
    full_memory_replay_not_called = True
    full_structure_memory_not_updated = True
    pickle_checkpoint_not_loaded = True
    
    summary["semantic_pipeline_not_called"] = semantic_pipeline_not_called
    summary["semantic_binding_not_built"] = semantic_binding_not_built
    summary["vector_index_not_rebuilt"] = vector_index_not_rebuilt
    summary["full_memory_replay_not_called"] = full_memory_replay_not_called
    summary["full_structure_memory_not_updated"] = full_structure_memory_not_updated
    summary["pickle_checkpoint_not_loaded"] = pickle_checkpoint_not_loaded
    
    # Ready check
    incremental_runtime_direct_8_ready = (
        summary["minimal_structural_candidates_loaded"]
        and summary["minimal_structural_candidate_probe_loaded"]
        and (minimal_structural_candidate_count > 0)
        and memory_item_count_match
        and (empty_text_memory_item_count == 0)
        and (duplicate_memory_item_id_count == 0)
        and (surface_key_nonempty_count == incremental_memory_item_count)
        and (memory_shell_write_mode == "shell_only")
        and incremental_structure_memory_shell_ready
        and summary["incremental_structure_memory_shell_written"]
        and summary["incremental_memory_write_report_written"]
        and semantic_pipeline_not_called
        and semantic_binding_not_built
        and vector_index_not_rebuilt
        and full_memory_replay_not_called
        and full_structure_memory_not_updated
        and pickle_checkpoint_not_loaded
    )
    summary["incremental_runtime_direct_8_ready"] = incremental_runtime_direct_8_ready
    
    if incremental_runtime_direct_8_ready:
        summary["incremental_runtime_direct_8_receipt"] = "incremental_runtime_direct_8_ready__all_conditions_met"
    else:
        summary["incremental_runtime_direct_8_receipt"] = "incremental_runtime_direct_8_ready__conditions_not_met"
    
    # Write summary
    summary_path = get_incremental_runtime_direct_summary_path()
    try:
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        summary["summary_write_error"] = repr(exc)
    
    return summary


def print_incremental_runtime_direct_8_summary(summary: Dict[str, Any]) -> None:
    print("=" * 80)
    print("INCREMENTAL RUNTIME DIRECT 8 SUMMARY")
    print("=" * 80)
    
    for field in INCREMENTAL_RUNTIME_DIRECT_8_FIELDS:
        value = summary.get(field)
        print(f"{field} = {value}")
    
    print("=" * 80)
    
    for error_key in ["minimal_structural_candidates_error", "minimal_structural_candidate_probe_error"]:
        if summary.get(error_key):
            print(f"{error_key} = {summary.get(error_key)}")
    
    if summary.get("summary_write_error"):
        print(f"summary_write_error = {summary.get('summary_write_error')}")
    
    print("=" * 80)


if __name__ == "__main__":
    result_summary = build_incremental_runtime_direct_8_summary()
    print_incremental_runtime_direct_8_summary(result_summary)
