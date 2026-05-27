from __future__ import annotations

import json
import pickle
import time
from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import Any, Dict, List, Tuple


# ============================================================================
# RUNTIME-DIRECT-DEEPENING-0
# ============================================================================
#
# 第二段新文件启动版。
#
# 边界：
# - 不 import SCALE-EXPANSION-1.1.2.py
# - 不调用 full mainline
# - 不读取 corpus input
# - 只读取第一段产物，并转换为标准化 ArtifactRuntimeView
# - checkpoint pickle 只做兼容 probe；第二段后续默认消费 view，不消费旧对象
#
# 输出：
# - runtime_direct_deepening_0 summary
# - artifact_runtime_view.json
# ============================================================================

CURRENT_VERSION = "RUNTIME-DIRECT-DEEPENING-0"
ARTIFACT_VIEW_SCHEMA_VERSION = "artifact_runtime_view_v0"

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


if __name__ == "__main__":
    result_summary = build_runtime_direct_deepening_0_summary()
    print_runtime_direct_deepening_0_summary(result_summary)
