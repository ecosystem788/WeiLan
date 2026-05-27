from __future__ import annotations

import json
import pickle
import time
from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import Any, Dict, List, Tuple


# ============================================================================
# VECTOR-DEFAULT-RECALL-1
# ============================================================================
#
# 第二段新文件启动版。
#
# 边界：
# - 不 import SCALE-EXPANSION-1.1.2.py
# - 不调用 full mainline
# - 不读取 corpus input
# - 只做默认候选召回
# - vector 只缩小候选范围
# - semantic_judgment_preserved 固定为不改 semantic binding / semantic attractor / semantic export / checkpoint / delta
#
# 输出：
# - runtime_direct_deepening_0 summary
# - artifact_runtime_view.json
# - compact_runtime_schedule.json
# - compact_runtime_schedule_1_summary.json
# - vector_default_recall.json
# - vector_default_recall_1_summary.json
# ============================================================================

CURRENT_VERSION = "VECTOR-DEFAULT-RECALL-1"
ARTIFACT_VIEW_SCHEMA_VERSION = "artifact_runtime_view_v0"
COMPACT_RUNTIME_SCHEDULE_SCHEMA_VERSION = "compact_runtime_schedule_v1"
VECTOR_DEFAULT_RECALL_SCHEMA_VERSION = "vector_default_recall_v1"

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


if __name__ == "__main__":
    result_summary = build_vector_default_recall_1_summary()
    print_vector_default_recall_1_summary(result_summary)
