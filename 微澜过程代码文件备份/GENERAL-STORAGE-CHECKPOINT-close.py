# ============================================================================
# GENERAL-STORAGE-CHECKPOINT-close
# ============================================================================
#
# General Storage Checkpoint Close 版本。
#
# 本版定位：
# 冻结第 4 轮 GENERAL-INGEST / STORAGE-CHECKPOINT。
# 生成新的 runtime main entry、handoff、close summary。
# 后续第 5 轮从 close 入口读取。
# 只读取第 4 轮产物，不继续 ingest 第三段。
#
# 输出：
# - runtime_main_entry.json
# - general_storage_checkpoint_handoff.json
# - general_storage_checkpoint_close_summary.json
# ============================================================================

CURRENT_VERSION = "GENERAL-STORAGE-CHECKPOINT-close"
CORPUS_SOURCE_ID = "multi_shard_growth_1"
SOURCE_PROFILE = "multi_11026"

SOURCE_SPINE_CLOSE_VERSION = "WIR-RUNTIME-SPINE-close"
SOURCE_GENERAL_INGEST_1_VERSION = "GENERAL-INGEST-1"
SOURCE_STORAGE_CHECKPOINT_1_VERSION = "STORAGE-CHECKPOINT-1"
SOURCE_GENERAL_INGEST_2_VERSION = "GENERAL-INGEST-2"
SOURCE_STORAGE_CHECKPOINT_2_VERSION = "STORAGE-CHECKPOINT-2"

RUNTIME_STAGE = "general_storage_checkpoint_closed"

NEXT_ROUND = "COMPACT-ARCHIVE-RECALL"
NEXT_PRIMARY_ROUTE = "compact_archive_recall"
NEXT_PRIMARY_FILE_EXPECTED = "COMPACT-ARCHIVE-RECALL-1.py"

CONTINUE_INGEST_ROUTE = "general_ingest_continue"
CONTINUE_INGEST_FILE_EXPECTED = "GENERAL-INGEST-3.py"

SHALLOW_REF_ARTIFACT_NAMES = {
    "scale_11026_memory_shell",
    "scale_11026_input_records",
}

FULL_METADATA_ARTIFACT_NAMES = {
    "frozen_runtime_handoff_view",
    "scale_ladder_2_2_summary",
    "scale_ladder_2_2_report",
    "scale_11026_runtime_report",
}

from pathlib import Path
import json
import os
from typing import Dict, Any, List


# ============================================================================
# Path functions
# ============================================================================

def get_artifact_root() -> Path:
    return Path("checkpoints") / CORPUS_SOURCE_ID / SOURCE_PROFILE


def get_runtime_direct_root() -> Path:
    return get_artifact_root() / "runtime_direct_deepening"


def get_wir_runtime_spine_close_dir() -> Path:
    return get_runtime_direct_root() / "wir_runtime_spine_close"


def get_clean_runtime_main_entry_path() -> Path:
    return get_wir_runtime_spine_close_dir() / "clean_runtime_main_entry.json"


def get_wir_runtime_spine_handoff_path() -> Path:
    return get_wir_runtime_spine_close_dir() / "wir_runtime_spine_handoff.json"


def get_wir_runtime_spine_close_summary_path() -> Path:
    return get_wir_runtime_spine_close_dir() / "wir_runtime_spine_close_summary.json"


def get_spine_2_input_batch_manifest_path() -> Path:
    return get_runtime_direct_root() / "wir_runtime_spine_2" / "input_batch_manifest.json"


def get_spine_2_runtime_batch_state_path() -> Path:
    return get_runtime_direct_root() / "wir_runtime_spine_2" / "runtime_batch_state.json"


def get_wir_runtime_spine_close_dir() -> Path:
    return get_runtime_direct_root() / "wir_runtime_spine_close"


def get_clean_runtime_main_entry_path() -> Path:
    return get_wir_runtime_spine_close_dir() / "clean_runtime_main_entry.json"


def get_wir_runtime_spine_handoff_path() -> Path:
    return get_wir_runtime_spine_close_dir() / "wir_runtime_spine_handoff.json"


def get_wir_runtime_spine_close_summary_path() -> Path:
    return get_wir_runtime_spine_close_dir() / "wir_runtime_spine_close_summary.json"


def get_general_ingest_1_dir() -> Path:
    return get_runtime_direct_root() / "general_ingest_1"


def get_general_ingest_1_summary_path() -> Path:
    return get_general_ingest_1_dir() / "general_ingest_1_summary.json"


def get_storage_checkpoint_1_dir() -> Path:
    return get_runtime_direct_root() / "storage_checkpoint_1"


def get_storage_checkpoint_1_delta_manifest_path() -> Path:
    return get_storage_checkpoint_1_dir() / "delta_manifest.json"


def get_storage_checkpoint_1_checkpoint_state_path() -> Path:
    return get_storage_checkpoint_1_dir() / "checkpoint_state.json"


def get_storage_checkpoint_1_summary_path() -> Path:
    return get_storage_checkpoint_1_dir() / "storage_checkpoint_1_summary.json"


def get_general_ingest_2_dir() -> Path:
    return get_runtime_direct_root() / "general_ingest_2"


def get_general_ingest_2_summary_path() -> Path:
    return get_general_ingest_2_dir() / "general_ingest_2_summary.json"


def get_storage_checkpoint_2_dir() -> Path:
    return get_runtime_direct_root() / "storage_checkpoint_2"


def get_storage_checkpoint_2_delta_manifest_path() -> Path:
    return get_storage_checkpoint_2_dir() / "delta_manifest.json"


def get_storage_checkpoint_2_checkpoint_state_path() -> Path:
    return get_storage_checkpoint_2_dir() / "checkpoint_state.json"


def get_storage_checkpoint_2_summary_path() -> Path:
    return get_storage_checkpoint_2_dir() / "storage_checkpoint_2_summary.json"


def get_general_storage_checkpoint_close_dir() -> Path:
    return get_runtime_direct_root() / "general_storage_checkpoint_close"


def get_runtime_main_entry_path() -> Path:
    return get_general_storage_checkpoint_close_dir() / "runtime_main_entry.json"


def get_general_storage_checkpoint_handoff_path() -> Path:
    return get_general_storage_checkpoint_close_dir() / "general_storage_checkpoint_handoff.json"


def get_general_storage_checkpoint_close_summary_path() -> Path:
    return get_general_storage_checkpoint_close_dir() / "general_storage_checkpoint_close_summary.json"


def get_handoff_view_path() -> Path:
    return get_runtime_direct_root() / "frozen_runtime_handoff_1" / "frozen_runtime_handoff_view.json"


def get_scale_ladder_2_2_dir() -> Path:
    return get_runtime_direct_root() / "scale_ladder_2_2"


def get_scale_ladder_2_2_summary_path() -> Path:
    return get_scale_ladder_2_2_dir() / "scale_ladder_2_2_summary.json"


def get_scale_ladder_2_2_report_path() -> Path:
    return get_scale_ladder_2_2_dir() / "scale_ladder_2_2_report.json"


def get_scale_11026_dir() -> Path:
    return get_scale_ladder_2_2_dir() / "scale_11026"


def get_scale_11026_memory_shell_path() -> Path:
    return get_scale_11026_dir() / "scale_new_memory_shell.json"


def get_scale_11026_input_records_path() -> Path:
    return get_scale_11026_dir() / "scale_input_records.json"


def get_scale_11026_runtime_report_path() -> Path:
    return get_scale_11026_dir() / "scale_runtime_report.json"



def get_wir_runtime_spine_close_dir() -> Path:
    return get_runtime_direct_root() / "wir_runtime_spine_close"


def get_clean_runtime_main_entry_path() -> Path:
    return get_wir_runtime_spine_close_dir() / "clean_runtime_main_entry.json"


def get_wir_runtime_spine_handoff_path() -> Path:
    return get_wir_runtime_spine_close_dir() / "wir_runtime_spine_handoff.json"


def get_wir_runtime_spine_close_summary_path() -> Path:
    return get_wir_runtime_spine_close_dir() / "wir_runtime_spine_close_summary.json"


# ============================================================================
# JSON helpers
# ============================================================================

def load_json(path: Path) -> Dict[str, Any]:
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
            data = json.load(f)
        result["loaded"] = True
        result["data"] = data
    except Exception as exc:
        result["error"] = repr(exc)
    return result


def write_json(path: Path, data: Dict[str, Any]) -> bool:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


def build_artifact_ref(name: str, path: Path, load_mode: str) -> Dict[str, Any]:
    ref = {
        "artifact_name": name,
        "path": str(path),
        "exists": path.exists(),
        "ref_ready": False,
        "load_mode": load_mode,
        "full_json_loaded": False,
        "size_bytes": 0,
        "modified_time": 0.0,
        "schema_version": "",
        "current_version": "",
        "load_error": "",
    }
    
    if not path.exists():
        return ref
    
    try:
        stat = path.stat()
        ref["size_bytes"] = stat.st_size
        ref["modified_time"] = stat.st_mtime
        
        if load_mode == "shallow_ref":
            # shallow_ref: only check exists / size_bytes / modified_time
            # do not call load_json(path)
            # do not read full JSON
            ref["ref_ready"] = path.exists() and stat.st_size > 0
        elif load_mode == "full_metadata":
            # full_metadata: can call load_json(path)
            # read schema_version / current_version from JSON
            full_result = load_json(path)
            if full_result["loaded"]:
                ref["full_json_loaded"] = True
                ref["ref_ready"] = True
                ref["schema_version"] = full_result["data"].get("schema_version", "")
                ref["current_version"] = full_result["data"].get("current_version", "")
    except Exception as exc:
        ref["load_error"] = repr(exc)
    
    return ref


# ============================================================================
# Load input record slice
# ============================================================================

# ============================================================================
# Write delta shard JSONL
# ============================================================================

def write_delta_shard_jsonl(delta_items: List[Dict[str, Any]], shard_path: Path) -> Dict[str, Any]:
    result = {
        "delta_shard_written": False,
        "delta_shard_item_count": 0,
        "delta_shard_size_bytes": 0
    }
    
    try:
        shard_path.parent.mkdir(parents=True, exist_ok=True)
        with shard_path.open("w", encoding="utf-8") as f:
            for item in delta_items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        
        result["delta_shard_written"] = True
        result["delta_shard_item_count"] = len(delta_items)
        result["delta_shard_size_bytes"] = shard_path.stat().st_size
    except Exception:
        pass
    
    return result


# ============================================================================
# Build storage delta manifest
# ============================================================================

def build_storage_delta_manifest(
    ingest_delta_manifest: Dict[str, Any],
    runtime_cursor_next: Dict[str, Any],
    previous_delta_manifest: Dict[str, Any],
    previous_checkpoint_state: Dict[str, Any],
    delta_shard_item_count: int,
    delta_shard_size_bytes: int
) -> Dict[str, Any]:
    delta_item_count = ingest_delta_manifest.get("delta_item_count", 0)
    cursor_start = ingest_delta_manifest.get("checkpoint_cursor_before", 0)
    cursor_end = ingest_delta_manifest.get("batch_cursor_after", 0)
    
    record_index_start = ingest_delta_manifest.get("record_index_start", 0)
    record_index_end = ingest_delta_manifest.get("record_index_end", 0)
    
    previous_cursor_end = previous_delta_manifest.get("cursor_end", 0)
    previous_record_index_end = previous_delta_manifest.get("record_index_end", 0)
    
    checkpoint_continuity = (cursor_start == previous_cursor_end)
    no_record_overlap = ingest_delta_manifest.get("no_record_overlap_with_previous_shard", False)
    
    return {
        "schema_version": "storage_checkpoint_2_delta_manifest_v1",
        "current_version": CURRENT_VERSION,
        
        "source_ingest_version": SOURCE_GENERAL_INGEST_VERSION,
        
        "source_delta_manifest_ref": {
            "path": str(get_ingest_delta_manifest_path()),
            "delta_manifest_id": ingest_delta_manifest.get("delta_manifest_id", "")
        },
        
        "source_runtime_cursor_next_ref": {
            "path": str(get_runtime_cursor_next_path())
        },
        
        "previous_delta_manifest_ref": {
            "path": str(get_storage_checkpoint_1_delta_manifest_path()),
            "previous_delta_shard_id": PREVIOUS_DELTA_SHARD_ID,
            "previous_cursor_start": previous_delta_manifest.get("cursor_start", 0),
            "previous_cursor_end": previous_cursor_end,
            "previous_record_index_start": previous_delta_manifest.get("record_index_start", 0),
            "previous_record_index_end": previous_record_index_end
        },
        
        "delta_shard_id": DELTA_SHARD_ID,
        "delta_shard_path": str(get_delta_shard_path()),
        "delta_shard_format": "jsonl",
        "append_only": True,
        
        "delta_item_count": delta_item_count,
        "delta_shard_item_count": delta_shard_item_count,
        "delta_shard_size_bytes": delta_shard_size_bytes,
        
        "cursor_start": cursor_start,
        "cursor_end": cursor_end,
        
        "record_index_start": record_index_start,
        "record_index_end": record_index_end,
        
        "previous_cursor_end": previous_cursor_end,
        "previous_record_index_end": previous_record_index_end,
        
        "checkpoint_continuity_ready": checkpoint_continuity,
        "no_record_overlap_with_previous_shard": no_record_overlap,
        
        "payload_ref_only": True,
        "full_memory_shell_rewrite": False,
        "input_records_loaded": False,
        
        "delta_manifest_ready": True
    }


# ============================================================================
# Build checkpoint state
# ============================================================================

def build_checkpoint_state(
    runtime_cursor_next: Dict[str, Any],
    storage_delta_manifest: Dict[str, Any],
    previous_checkpoint_state: Dict[str, Any]
) -> Dict[str, Any]:
    checkpoint_cursor = runtime_cursor_next.get("processed_record_count_after", 0)
    checkpoint_processed_record_count = checkpoint_cursor
    batch_record_count = runtime_cursor_next.get("batch_record_count", 0)
    checkpoint_pending_record_count = batch_record_count - checkpoint_processed_record_count
    
    previous_checkpoint_cursor = previous_checkpoint_state.get("checkpoint_cursor", 0)
    previous_delta_shard_id = previous_checkpoint_state.get("last_delta_shard_id", PREVIOUS_DELTA_SHARD_ID)
    
    delta_shard_chain = [PREVIOUS_DELTA_SHARD_ID, DELTA_SHARD_ID]
    
    return {
        "schema_version": "storage_checkpoint_2_checkpoint_state_v1",
        "current_version": CURRENT_VERSION,
        
        "checkpoint_id": CHECKPOINT_ID,
        "checkpoint_status": "checkpoint_ready",
        
        "source_runtime_stage": "storage_checkpoint_pending",
        "next_runtime_stage": "general_storage_checkpoint_close_pending",
        
        "batch_manifest_id": runtime_cursor_next.get("batch_manifest_id", ""),
        "batch_record_count": batch_record_count,
        
        "previous_checkpoint_id": PREVIOUS_CHECKPOINT_ID,
        "previous_checkpoint_cursor": previous_checkpoint_cursor,
        
        "checkpoint_cursor": checkpoint_cursor,
        "checkpoint_processed_record_count": checkpoint_processed_record_count,
        "checkpoint_pending_record_count": checkpoint_pending_record_count,
        
        "previous_delta_shard_id": previous_delta_shard_id,
        "last_delta_shard_id": DELTA_SHARD_ID,
        "last_delta_shard_path": str(get_delta_shard_path()),
        
        "delta_shard_chain": delta_shard_chain,
        
        "delta_manifest_ref": {
            "path": str(get_storage_delta_manifest_path())
        },
        
        "checkpoint_continuity_ready": True,
        "resume_ready": True,
        "append_only_write_ready": True,
        
        "full_memory_shell_rewrite": False,
        "record_reprocessed": False,
        "input_records_loaded": False,
        
        "next_primary_route": NEXT_PRIMARY_ROUTE,
        "next_primary_file_expected": NEXT_PRIMARY_FILE_EXPECTED
    }


# ============================================================================
# Build summary
# ============================================================================

def build_storage_checkpoint_2_summary() -> Dict[str, Any]:
    # Read GENERAL-INGEST-2 files
    ingest_delta_items_result = load_json(get_ingest_delta_items_path())
    ingest_delta_manifest_result = load_json(get_ingest_delta_manifest_path())
    runtime_cursor_next_result = load_json(get_runtime_cursor_next_path())
    general_ingest_2_summary_result = load_json(get_general_ingest_2_summary_path())
    
    # Read STORAGE-CHECKPOINT-1 files
    previous_checkpoint_state_result = load_json(get_storage_checkpoint_1_checkpoint_state_path())
    previous_delta_manifest_result = load_json(get_storage_checkpoint_1_delta_manifest_path())
    previous_storage_checkpoint_1_summary_result = load_json(get_storage_checkpoint_1_summary_path())
    
    ingest_delta_items_loaded = ingest_delta_items_result["loaded"]
    ingest_delta_manifest_loaded = ingest_delta_manifest_result["loaded"]
    runtime_cursor_next_loaded = runtime_cursor_next_result["loaded"]
    general_ingest_2_summary_loaded = general_ingest_2_summary_result["loaded"]
    
    previous_checkpoint_state_loaded = previous_checkpoint_state_result["loaded"]
    previous_delta_manifest_loaded = previous_delta_manifest_result["loaded"]
    previous_storage_checkpoint_1_summary_loaded = previous_storage_checkpoint_1_summary_result["loaded"]
    
    # Check GENERAL-INGEST-2 ready status
    general_ingest_2_summary_data = general_ingest_2_summary_result.get("data", {})
    source_general_ingest_2_ready = general_ingest_2_summary_data.get("general_ingest_2_ready", False)
    
    # Check STORAGE-CHECKPOINT-1 ready status
    previous_storage_checkpoint_1_summary_data = previous_storage_checkpoint_1_summary_result.get("data", {})
    previous_storage_checkpoint_1_ready = previous_storage_checkpoint_1_summary_data.get("storage_checkpoint_1_ready", False)
    
    # Get data
    ingest_delta_manifest_data = ingest_delta_manifest_result.get("data", {})
    runtime_cursor_next_data = runtime_cursor_next_result.get("data", {})
    previous_checkpoint_state_data = previous_checkpoint_state_result.get("data", {})
    previous_delta_manifest_data = previous_delta_manifest_result.get("data", {})
    
    # Read delta items
    delta_items = ingest_delta_items_result.get("data", [])
    
    # Write delta shard
    delta_shard_result = write_delta_shard_jsonl(delta_items, get_delta_shard_path())
    delta_shard_written = delta_shard_result["delta_shard_written"]
    delta_shard_item_count = delta_shard_result["delta_shard_item_count"]
    delta_shard_size_bytes = delta_shard_result["delta_shard_size_bytes"]
    
    # Build delta manifest
    storage_delta_manifest = build_storage_delta_manifest(
        ingest_delta_manifest_data,
        runtime_cursor_next_data,
        previous_delta_manifest_data,
        previous_checkpoint_state_data,
        delta_shard_item_count,
        delta_shard_size_bytes
    )
    
    # Build checkpoint state
    checkpoint_state = build_checkpoint_state(
        runtime_cursor_next_data,
        storage_delta_manifest,
        previous_checkpoint_state_data
    )
    
    # Write output files
    storage_checkpoint_2_dir = get_storage_checkpoint_2_dir()
    storage_checkpoint_2_dir.mkdir(parents=True, exist_ok=True)
    
    delta_manifest_written = write_json(get_storage_delta_manifest_path(), storage_delta_manifest)
    checkpoint_state_written = write_json(get_checkpoint_state_path(), checkpoint_state)
    
    # Calculate values
    delta_item_count = ingest_delta_manifest_data.get("delta_item_count", 0)
    
    append_only_write_ready = storage_delta_manifest.get("append_only", False)
    resume_ready = checkpoint_state.get("resume_ready", False)
    checkpoint_continuity_ready = storage_delta_manifest.get("checkpoint_continuity_ready", False)
    
    checkpoint_id = checkpoint_state.get("checkpoint_id", "")
    previous_checkpoint_id = checkpoint_state.get("previous_checkpoint_id", "")
    previous_checkpoint_cursor = checkpoint_state.get("previous_checkpoint_cursor", 0)
    checkpoint_cursor = checkpoint_state.get("checkpoint_cursor", 0)
    checkpoint_processed_record_count = checkpoint_state.get("checkpoint_processed_record_count", 0)
    checkpoint_pending_record_count = checkpoint_state.get("checkpoint_pending_record_count", 0)
    
    previous_delta_shard_id = checkpoint_state.get("previous_delta_shard_id", "")
    last_delta_shard_id = checkpoint_state.get("last_delta_shard_id", "")
    delta_shard_chain = checkpoint_state.get("delta_shard_chain", [])
    
    cursor_start = storage_delta_manifest.get("cursor_start", 0)
    cursor_end = storage_delta_manifest.get("cursor_end", 0)
    previous_cursor_end = storage_delta_manifest.get("previous_cursor_end", 0)
    
    record_index_start = storage_delta_manifest.get("record_index_start", 0)
    record_index_end = storage_delta_manifest.get("record_index_end", 0)
    previous_record_index_end = storage_delta_manifest.get("previous_record_index_end", 0)
    no_record_overlap = storage_delta_manifest.get("no_record_overlap_with_previous_shard", False)
    
    full_memory_shell_rewrite = storage_delta_manifest.get("full_memory_shell_rewrite", False)
    record_reprocessed = checkpoint_state.get("record_reprocessed", False)
    input_records_loaded = storage_delta_manifest.get("input_records_loaded", False)
    
    source_runtime_stage = checkpoint_state.get("source_runtime_stage", "")
    next_runtime_stage = checkpoint_state.get("next_runtime_stage", "")
    next_primary_route = checkpoint_state.get("next_primary_route", "")
    next_primary_file_expected = checkpoint_state.get("next_primary_file_expected", "")
    
    # Build initial summary with ready=False
    summary = {
        "storage_checkpoint_2_ready": False,
        
        "source_general_ingest_2_ready": source_general_ingest_2_ready,
        "previous_storage_checkpoint_1_ready": previous_storage_checkpoint_1_ready,
        
        "ingest_delta_items_loaded": ingest_delta_items_loaded,
        "ingest_delta_manifest_loaded": ingest_delta_manifest_loaded,
        "runtime_cursor_next_loaded": runtime_cursor_next_loaded,
        "general_ingest_2_summary_loaded": general_ingest_2_summary_loaded,
        
        "previous_checkpoint_state_loaded": previous_checkpoint_state_loaded,
        "previous_delta_manifest_loaded": previous_delta_manifest_loaded,
        "previous_storage_checkpoint_1_summary_loaded": previous_storage_checkpoint_1_summary_loaded,
        
        "delta_item_count": delta_item_count,
        "delta_shard_written": delta_shard_written,
        "delta_shard_item_count": delta_shard_item_count,
        "delta_shard_size_bytes": delta_shard_size_bytes,
        "delta_manifest_written": delta_manifest_written,
        "checkpoint_state_written": checkpoint_state_written,
        
        "append_only_write_ready": append_only_write_ready,
        "resume_ready": resume_ready,
        "checkpoint_continuity_ready": checkpoint_continuity_ready,
        
        "checkpoint_id": checkpoint_id,
        "previous_checkpoint_id": previous_checkpoint_id,
        "previous_checkpoint_cursor": previous_checkpoint_cursor,
        "checkpoint_cursor": checkpoint_cursor,
        "checkpoint_processed_record_count": checkpoint_processed_record_count,
        "checkpoint_pending_record_count": checkpoint_pending_record_count,
        
        "previous_delta_shard_id": previous_delta_shard_id,
        "last_delta_shard_id": last_delta_shard_id,
        "delta_shard_chain": delta_shard_chain,
        
        "cursor_start": cursor_start,
        "cursor_end": cursor_end,
        "previous_cursor_end": previous_cursor_end,
        
        "record_index_start": record_index_start,
        "record_index_end": record_index_end,
        "previous_record_index_end": previous_record_index_end,
        "no_record_overlap_with_previous_shard": no_record_overlap,
        
        "full_memory_shell_rewrite": full_memory_shell_rewrite,
        "record_reprocessed": record_reprocessed,
        "input_records_loaded": input_records_loaded,
        
        "source_runtime_stage": source_runtime_stage,
        "next_runtime_stage": next_runtime_stage,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        
        "storage_checkpoint_2_summary_written": False,
        "storage_checkpoint_2_receipt": "storage_checkpoint_2_not_ready"
    }
    
    # Check ready conditions
    storage_checkpoint_2_ready = (
        source_general_ingest_2_ready == True and
        previous_storage_checkpoint_1_ready == True and
        
        ingest_delta_items_loaded == True and
        ingest_delta_manifest_loaded == True and
        runtime_cursor_next_loaded == True and
        general_ingest_2_summary_loaded == True and
        
        previous_checkpoint_state_loaded == True and
        previous_delta_manifest_loaded == True and
        previous_storage_checkpoint_1_summary_loaded == True and
        
        delta_item_count == 120 and
        delta_shard_written == True and
        delta_shard_item_count == 120 and
        delta_manifest_written == True and
        checkpoint_state_written == True and
        
        append_only_write_ready == True and
        resume_ready == True and
        checkpoint_continuity_ready == True and
        
        previous_checkpoint_cursor == 120 and
        checkpoint_cursor == 240 and
        checkpoint_processed_record_count == 240 and
        checkpoint_pending_record_count == 10786 and
        
        previous_delta_shard_id == "delta_shard_000001" and
        last_delta_shard_id == "delta_shard_000002" and
        delta_shard_chain == ["delta_shard_000001", "delta_shard_000002"] and
        
        cursor_start == 120 and
        cursor_end == 240 and
        previous_cursor_end == 120 and
        
        record_index_start == 120 and
        record_index_end == 239 and
        previous_record_index_end == 119 and
        no_record_overlap == True and
        
        full_memory_shell_rewrite == False and
        record_reprocessed == False and
        input_records_loaded == False and
        
        source_runtime_stage == "storage_checkpoint_pending" and
        next_runtime_stage == "general_storage_checkpoint_close_pending" and
        next_primary_route == "general_storage_checkpoint_close"
    )
    
    # Update summary based on ready status
    summary["storage_checkpoint_2_ready"] = storage_checkpoint_2_ready
    if storage_checkpoint_2_ready:
        summary["storage_checkpoint_2_receipt"] = "storage_checkpoint_2_ready__second_delta_shard_checkpoint_written"
    
    # Write summary file
    storage_checkpoint_2_summary_written = write_json(get_storage_checkpoint_2_summary_path(), summary)
    summary["storage_checkpoint_2_summary_written"] = storage_checkpoint_2_summary_written
    
    return summary


# ============================================================================
# Build runtime main entry
# ============================================================================

def build_runtime_main_entry(
    spine_close_main_entry: Dict[str, Any],
    storage_checkpoint_1_delta_manifest: Dict[str, Any],
    storage_checkpoint_1_checkpoint_state: Dict[str, Any],
    storage_checkpoint_2_delta_manifest: Dict[str, Any],
    storage_checkpoint_2_checkpoint_state: Dict[str, Any]
) -> Dict[str, Any]:
    checkpoint_cursor = storage_checkpoint_2_checkpoint_state.get("checkpoint_cursor", 0)
    checkpoint_processed_record_count = storage_checkpoint_2_checkpoint_state.get("checkpoint_processed_record_count", 0)
    checkpoint_pending_record_count = storage_checkpoint_2_checkpoint_state.get("checkpoint_pending_record_count", 0)
    
    delta_shard_chain = storage_checkpoint_2_checkpoint_state.get("delta_shard_chain", [])
    delta_shard_count = len(delta_shard_chain)
    
    # Calculate total delta items
    delta_1_items = storage_checkpoint_1_delta_manifest.get("delta_item_count", 0)
    delta_2_items = storage_checkpoint_2_delta_manifest.get("delta_item_count", 0)
    delta_total_item_count = delta_1_items + delta_2_items
    
    checkpoint_continuity = storage_checkpoint_2_delta_manifest.get("checkpoint_continuity_ready", False)
    no_record_overlap = storage_checkpoint_2_delta_manifest.get("no_record_overlap_with_previous_shard", False)
    
    full_memory_shell_rewrite = storage_checkpoint_2_checkpoint_state.get("full_memory_shell_rewrite", False)
    record_reprocessed = storage_checkpoint_2_checkpoint_state.get("record_reprocessed", False)
    input_records_loaded = storage_checkpoint_2_checkpoint_state.get("input_records_loaded", False)
    
    return {
        "schema_version": "general_storage_checkpoint_close_runtime_main_entry_v1",
        "current_version": CURRENT_VERSION,
        
        "runtime_stage": RUNTIME_STAGE,
        "runtime_entry_ready": True,
        
        "source_spine_entry_ref": {
            "path": str(get_clean_runtime_main_entry_path())
        },
        
        "latest_checkpoint_ref": {
            "path": str(get_storage_checkpoint_2_checkpoint_state_path()),
            "checkpoint_id": storage_checkpoint_2_checkpoint_state.get("checkpoint_id", ""),
            "checkpoint_cursor": checkpoint_cursor
        },
        
        "latest_delta_manifest_ref": {
            "path": str(get_storage_checkpoint_2_delta_manifest_path()),
            "delta_shard_id": storage_checkpoint_2_delta_manifest.get("delta_shard_id", "")
        },
        
        "checkpoint_cursor": checkpoint_cursor,
        "checkpoint_processed_record_count": checkpoint_processed_record_count,
        "checkpoint_pending_record_count": checkpoint_pending_record_count,
        
        "delta_shard_count": delta_shard_count,
        "delta_total_item_count": delta_total_item_count,
        "delta_shard_chain": delta_shard_chain,
        
        "delta_manifest_refs": [
            {
                "path": str(get_storage_checkpoint_1_delta_manifest_path()),
                "delta_shard_id": storage_checkpoint_1_delta_manifest.get("delta_shard_id", ""),
                "cursor_start": storage_checkpoint_1_delta_manifest.get("cursor_start", 0),
                "cursor_end": storage_checkpoint_1_delta_manifest.get("cursor_end", 0),
                "record_index_start": storage_checkpoint_1_delta_manifest.get("record_index_start", 0),
                "record_index_end": storage_checkpoint_1_delta_manifest.get("record_index_end", 0)
            },
            {
                "path": str(get_storage_checkpoint_2_delta_manifest_path()),
                "delta_shard_id": storage_checkpoint_2_delta_manifest.get("delta_shard_id", ""),
                "cursor_start": storage_checkpoint_2_delta_manifest.get("cursor_start", 0),
                "cursor_end": storage_checkpoint_2_delta_manifest.get("cursor_end", 0),
                "record_index_start": storage_checkpoint_2_delta_manifest.get("record_index_start", 0),
                "record_index_end": storage_checkpoint_2_delta_manifest.get("record_index_end", 0)
            }
        ],
        
        "checkpoint_continuity_ready": checkpoint_continuity,
        "delta_shard_chain_ready": True,
        "no_record_overlap_ready": no_record_overlap,
        
        "full_memory_shell_rewrite": full_memory_shell_rewrite,
        "record_reprocessed": record_reprocessed,
        "input_records_loaded": input_records_loaded,
        
        "next_primary_route": NEXT_PRIMARY_ROUTE,
        "next_primary_file_expected": NEXT_PRIMARY_FILE_EXPECTED,
        
        "next_allowed_routes": [
            "compact_archive_recall",
            "general_ingest_continue",
            "dynamics_runtime_direct",
            "semantic_runtime_direct",
            "scale_ladder_3"
        ]
    }


# ============================================================================
# Build general_storage_checkpoint_handoff
# ============================================================================

def build_general_storage_checkpoint_handoff(runtime_main_entry: Dict[str, Any]) -> Dict[str, Any]:
    latest_checkpoint_ref = runtime_main_entry.get("latest_checkpoint_ref", {})
    delta_shard_chain = runtime_main_entry.get("delta_shard_chain", [])
    
    return {
        "schema_version": "general_storage_checkpoint_close_handoff_v1",
        "current_version": CURRENT_VERSION,
        
        "handoff_id": "general_storage_checkpoint_close_handoff_multi_11026_000001",
        "source_round": "round_4_general_ingest_storage_checkpoint",
        "handoff_status": "ready",
        
        "source_chain": [
            SOURCE_SPINE_CLOSE_VERSION,
            SOURCE_GENERAL_INGEST_1_VERSION,
            SOURCE_STORAGE_CHECKPOINT_1_VERSION,
            SOURCE_GENERAL_INGEST_2_VERSION,
            SOURCE_STORAGE_CHECKPOINT_2_VERSION,
            CURRENT_VERSION
        ],
        
        "main_entry_ref": {
            "path": str(get_runtime_main_entry_path()),
            "runtime_entry_ready": runtime_main_entry.get("runtime_entry_ready", False),
            "runtime_stage": runtime_main_entry.get("runtime_stage", "")
        },
        
        "latest_checkpoint_ref": {
            "path": str(get_storage_checkpoint_2_checkpoint_state_path()),
            "checkpoint_cursor": latest_checkpoint_ref.get("checkpoint_cursor", 0)
        },
        
        "delta_shard_chain": delta_shard_chain,
        
        "next_round": NEXT_ROUND,
        "next_primary_route": NEXT_PRIMARY_ROUTE,
        "next_primary_file_expected": NEXT_PRIMARY_FILE_EXPECTED,
        
        "continue_ingest_route": CONTINUE_INGEST_ROUTE,
        "continue_ingest_file_expected": CONTINUE_INGEST_FILE_EXPECTED,
        
        "required_read_refs": {
            "runtime_main_entry": str(get_runtime_main_entry_path()),
            "latest_checkpoint_state": str(get_storage_checkpoint_2_checkpoint_state_path()),
            "latest_delta_manifest": str(get_storage_checkpoint_2_delta_manifest_path())
        },
        
        "boundary": {
            "checkpoint_cursor": runtime_main_entry.get("checkpoint_cursor", 0),
            "delta_shard_count": runtime_main_entry.get("delta_shard_count", 0),
            "delta_total_item_count": runtime_main_entry.get("delta_total_item_count", 0),
            "full_memory_shell_rewrite": runtime_main_entry.get("full_memory_shell_rewrite", False),
            "record_reprocessed": runtime_main_entry.get("record_reprocessed", False),
            "input_records_loaded": runtime_main_entry.get("input_records_loaded", False)
        },
        
        "handoff_ready": True
    }


# ============================================================================
# Build close summary
# ============================================================================

def build_general_storage_checkpoint_close_summary() -> Dict[str, Any]:
    # Read WIR-RUNTIME-SPINE-close files
    spine_close_main_entry_result = load_json(get_clean_runtime_main_entry_path())
    spine_close_handoff_result = load_json(get_wir_runtime_spine_handoff_path())
    spine_close_summary_result = load_json(get_wir_runtime_spine_close_summary_path())
    
    # Read GENERAL-INGEST-1 summary
    general_ingest_1_summary_result = load_json(get_general_ingest_1_summary_path())
    
    # Read STORAGE-CHECKPOINT-1 files
    storage_checkpoint_1_delta_manifest_result = load_json(get_storage_checkpoint_1_delta_manifest_path())
    storage_checkpoint_1_checkpoint_state_result = load_json(get_storage_checkpoint_1_checkpoint_state_path())
    storage_checkpoint_1_summary_result = load_json(get_storage_checkpoint_1_summary_path())
    
    # Read GENERAL-INGEST-2 summary
    general_ingest_2_summary_result = load_json(get_general_ingest_2_summary_path())
    
    # Read STORAGE-CHECKPOINT-2 files
    storage_checkpoint_2_delta_manifest_result = load_json(get_storage_checkpoint_2_delta_manifest_path())
    storage_checkpoint_2_checkpoint_state_result = load_json(get_storage_checkpoint_2_checkpoint_state_path())
    storage_checkpoint_2_summary_result = load_json(get_storage_checkpoint_2_summary_path())
    
    # Check loaded status
    spine_close_main_entry_loaded = spine_close_main_entry_result["loaded"]
    spine_close_handoff_loaded = spine_close_handoff_result["loaded"]
    spine_close_summary_loaded = spine_close_summary_result["loaded"]
    
    general_ingest_1_summary_loaded = general_ingest_1_summary_result["loaded"]
    
    storage_checkpoint_1_delta_manifest_loaded = storage_checkpoint_1_delta_manifest_result["loaded"]
    storage_checkpoint_1_checkpoint_state_loaded = storage_checkpoint_1_checkpoint_state_result["loaded"]
    storage_checkpoint_1_summary_loaded = storage_checkpoint_1_summary_result["loaded"]
    
    general_ingest_2_summary_loaded = general_ingest_2_summary_result["loaded"]
    
    storage_checkpoint_2_delta_manifest_loaded = storage_checkpoint_2_delta_manifest_result["loaded"]
    storage_checkpoint_2_checkpoint_state_loaded = storage_checkpoint_2_checkpoint_state_result["loaded"]
    storage_checkpoint_2_summary_loaded = storage_checkpoint_2_summary_result["loaded"]
    
    # Check source ready status
    spine_close_summary_data = spine_close_summary_result.get("data", {})
    spine_close_ready = spine_close_summary_data.get("wir_runtime_spine_close_ready", False)
    
    general_ingest_1_summary_data = general_ingest_1_summary_result.get("data", {})
    general_ingest_1_ready = general_ingest_1_summary_data.get("general_ingest_1_ready", False)
    
    storage_checkpoint_1_summary_data = storage_checkpoint_1_summary_result.get("data", {})
    storage_checkpoint_1_ready = storage_checkpoint_1_summary_data.get("storage_checkpoint_1_ready", False)
    
    general_ingest_2_summary_data = general_ingest_2_summary_result.get("data", {})
    general_ingest_2_ready = general_ingest_2_summary_data.get("general_ingest_2_ready", False)
    
    storage_checkpoint_2_summary_data = storage_checkpoint_2_summary_result.get("data", {})
    storage_checkpoint_2_ready = storage_checkpoint_2_summary_data.get("storage_checkpoint_2_ready", False)
    
    # Get data
    storage_checkpoint_1_delta_manifest_data = storage_checkpoint_1_delta_manifest_result.get("data", {})
    storage_checkpoint_1_checkpoint_state_data = storage_checkpoint_1_checkpoint_state_result.get("data", {})
    
    storage_checkpoint_2_delta_manifest_data = storage_checkpoint_2_delta_manifest_result.get("data", {})
    storage_checkpoint_2_checkpoint_state_data = storage_checkpoint_2_checkpoint_state_result.get("data", {})
    
    # Build runtime main entry
    runtime_main_entry = build_runtime_main_entry(
        spine_close_main_entry_result.get("data", {}),
        storage_checkpoint_1_delta_manifest_data,
        storage_checkpoint_1_checkpoint_state_data,
        storage_checkpoint_2_delta_manifest_data,
        storage_checkpoint_2_checkpoint_state_data
    )
    
    # Build handoff
    handoff = build_general_storage_checkpoint_handoff(runtime_main_entry)
    
    # Write output files
    close_dir = get_general_storage_checkpoint_close_dir()
    close_dir.mkdir(parents=True, exist_ok=True)
    
    runtime_main_entry_written = write_json(get_runtime_main_entry_path(), runtime_main_entry)
    general_storage_checkpoint_handoff_written = write_json(get_general_storage_checkpoint_handoff_path(), handoff)
    
    # Calculate values
    runtime_entry_ready = runtime_main_entry.get("runtime_entry_ready", False)
    handoff_ready = handoff.get("handoff_ready", False)
    runtime_stage = runtime_main_entry.get("runtime_stage", "")
    
    checkpoint_cursor = runtime_main_entry.get("checkpoint_cursor", 0)
    checkpoint_processed_record_count = runtime_main_entry.get("checkpoint_processed_record_count", 0)
    checkpoint_pending_record_count = runtime_main_entry.get("checkpoint_pending_record_count", 0)
    
    delta_shard_count = runtime_main_entry.get("delta_shard_count", 0)
    delta_total_item_count = runtime_main_entry.get("delta_total_item_count", 0)
    delta_shard_chain = runtime_main_entry.get("delta_shard_chain", [])
    delta_shard_chain_ready = runtime_main_entry.get("delta_shard_chain_ready", False)
    checkpoint_continuity_ready = runtime_main_entry.get("checkpoint_continuity_ready", False)
    no_record_overlap_ready = runtime_main_entry.get("no_record_overlap_ready", False)
    
    full_memory_shell_rewrite = runtime_main_entry.get("full_memory_shell_rewrite", False)
    record_reprocessed = runtime_main_entry.get("record_reprocessed", False)
    input_records_loaded = runtime_main_entry.get("input_records_loaded", False)
    
    next_round = NEXT_ROUND
    next_primary_route = runtime_main_entry.get("next_primary_route", "")
    next_primary_file_expected = runtime_main_entry.get("next_primary_file_expected", "")
    continue_ingest_route = CONTINUE_INGEST_ROUTE
    continue_ingest_file_expected = CONTINUE_INGEST_FILE_EXPECTED
    
    # Build initial summary with ready=False
    summary = {
        "general_storage_checkpoint_close_ready": False,
        
        "spine_close_ready": spine_close_ready,
        "general_ingest_1_ready": general_ingest_1_ready,
        "storage_checkpoint_1_ready": storage_checkpoint_1_ready,
        "general_ingest_2_ready": general_ingest_2_ready,
        "storage_checkpoint_2_ready": storage_checkpoint_2_ready,
        
        "spine_close_main_entry_loaded": spine_close_main_entry_loaded,
        "general_ingest_1_summary_loaded": general_ingest_1_summary_loaded,
        "storage_checkpoint_1_delta_manifest_loaded": storage_checkpoint_1_delta_manifest_loaded,
        "storage_checkpoint_1_checkpoint_state_loaded": storage_checkpoint_1_checkpoint_state_loaded,
        "storage_checkpoint_1_summary_loaded": storage_checkpoint_1_summary_loaded,
        "general_ingest_2_summary_loaded": general_ingest_2_summary_loaded,
        "storage_checkpoint_2_delta_manifest_loaded": storage_checkpoint_2_delta_manifest_loaded,
        "storage_checkpoint_2_checkpoint_state_loaded": storage_checkpoint_2_checkpoint_state_loaded,
        "storage_checkpoint_2_summary_loaded": storage_checkpoint_2_summary_loaded,
        
        "runtime_main_entry_written": runtime_main_entry_written,
        "general_storage_checkpoint_handoff_written": general_storage_checkpoint_handoff_written,
        "general_storage_checkpoint_close_summary_written": False,
        
        "runtime_entry_ready": runtime_entry_ready,
        "handoff_ready": handoff_ready,
        "runtime_stage": runtime_stage,
        
        "checkpoint_cursor": checkpoint_cursor,
        "checkpoint_processed_record_count": checkpoint_processed_record_count,
        "checkpoint_pending_record_count": checkpoint_pending_record_count,
        
        "delta_shard_count": delta_shard_count,
        "delta_total_item_count": delta_total_item_count,
        "delta_shard_chain": delta_shard_chain,
        "delta_shard_chain_ready": delta_shard_chain_ready,
        "checkpoint_continuity_ready": checkpoint_continuity_ready,
        "no_record_overlap_ready": no_record_overlap_ready,
        
        "full_memory_shell_rewrite": full_memory_shell_rewrite,
        "record_reprocessed": record_reprocessed,
        "input_records_loaded": input_records_loaded,
        
        "next_round": next_round,
        "next_primary_route": next_primary_route,
        "next_primary_file_expected": next_primary_file_expected,
        "continue_ingest_route": continue_ingest_route,
        "continue_ingest_file_expected": continue_ingest_file_expected,
        
        "general_storage_checkpoint_close_receipt": "general_storage_checkpoint_close_not_ready"
    }
    
    # Check ready conditions
    general_storage_checkpoint_close_ready = (
        spine_close_ready == True and
        general_ingest_1_ready == True and
        storage_checkpoint_1_ready == True and
        general_ingest_2_ready == True and
        storage_checkpoint_2_ready == True and
        
        runtime_main_entry_written == True and
        general_storage_checkpoint_handoff_written == True and
        
        runtime_entry_ready == True and
        handoff_ready == True and
        runtime_stage == "general_storage_checkpoint_closed" and
        
        checkpoint_cursor == 240 and
        checkpoint_processed_record_count == 240 and
        checkpoint_pending_record_count == 10786 and
        
        delta_shard_count == 2 and
        delta_total_item_count == 240 and
        delta_shard_chain == ["delta_shard_000001", "delta_shard_000002"] and
        delta_shard_chain_ready == True and
        checkpoint_continuity_ready == True and
        no_record_overlap_ready == True and
        
        full_memory_shell_rewrite == False and
        record_reprocessed == False and
        input_records_loaded == False and
        
        next_primary_route == "compact_archive_recall" and
        next_primary_file_expected == "COMPACT-ARCHIVE-RECALL-1.py"
    )
    
    # Update summary based on ready status
    summary["general_storage_checkpoint_close_ready"] = general_storage_checkpoint_close_ready
    if general_storage_checkpoint_close_ready:
        summary["general_storage_checkpoint_close_receipt"] = "general_storage_checkpoint_close_ready__runtime_entry_frozen_at_checkpoint_240"
    
    # Write summary file
    general_storage_checkpoint_close_summary_written = write_json(get_general_storage_checkpoint_close_summary_path(), summary)
    summary["general_storage_checkpoint_close_summary_written"] = general_storage_checkpoint_close_summary_written
    
    return summary


# ============================================================================
# Print summary
# ============================================================================

def print_general_storage_checkpoint_close_summary(summary: Dict[str, Any]) -> None:
    print("=" * 80)
    print("GENERAL STORAGE CHECKPOINT CLOSE SUMMARY")
    print("=" * 80)
    
    fields = [
        "general_storage_checkpoint_close_ready",
        
        "spine_close_ready",
        "general_ingest_1_ready",
        "storage_checkpoint_1_ready",
        "general_ingest_2_ready",
        "storage_checkpoint_2_ready",
        
        "spine_close_main_entry_loaded",
        "general_ingest_1_summary_loaded",
        "storage_checkpoint_1_delta_manifest_loaded",
        "storage_checkpoint_1_checkpoint_state_loaded",
        "storage_checkpoint_1_summary_loaded",
        "general_ingest_2_summary_loaded",
        "storage_checkpoint_2_delta_manifest_loaded",
        "storage_checkpoint_2_checkpoint_state_loaded",
        "storage_checkpoint_2_summary_loaded",
        
        "runtime_main_entry_written",
        "general_storage_checkpoint_handoff_written",
        "general_storage_checkpoint_close_summary_written",
        
        "runtime_entry_ready",
        "handoff_ready",
        "runtime_stage",
        
        "checkpoint_cursor",
        "checkpoint_processed_record_count",
        "checkpoint_pending_record_count",
        
        "delta_shard_count",
        "delta_total_item_count",
        "delta_shard_chain",
        "delta_shard_chain_ready",
        "checkpoint_continuity_ready",
        "no_record_overlap_ready",
        
        "full_memory_shell_rewrite",
        "record_reprocessed",
        "input_records_loaded",
        
        "next_round",
        "next_primary_route",
        "next_primary_file_expected",
        "continue_ingest_route",
        "continue_ingest_file_expected",
        
        "general_storage_checkpoint_close_receipt",
    ]
    
    for field in fields:
        value = summary.get(field)
        print(f"{field} = {value}")
    
    print("=" * 80)


# ============================================================================
# Main entry
# ============================================================================

if __name__ == "__main__":
    summary = build_general_storage_checkpoint_close_summary()
    print_general_storage_checkpoint_close_summary(summary)
