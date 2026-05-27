# ============================================================================
# WIR-RUNTIME-SPINE-close
# ============================================================================
#
# Unified Runtime State Spine Initialization 版本。
#
# 本版定位：
# 冻结第 3 轮 WIR / runtime 主干。
# 只生成 clean runtime main entry / spine handoff / close summary。
# 不新增机制，不处理 records，不读取大 payload，不推进 cursor。
#
# 输出：
# - clean_runtime_main_entry.json
# - wir_runtime_spine_handoff.json
# - wir_runtime_spine_close_summary.json
# ============================================================================

CURRENT_VERSION = "WIR-RUNTIME-SPINE-close"
CORPUS_SOURCE_ID = "multi_shard_growth_1"
SOURCE_PROFILE = "multi_11026"
SOURCE_SCALE_VERSION = "SCALE-LADDER-2.2"
SOURCE_SCALE_RECORD_COUNT = 11026

SOURCE_SPINE_1_1_VERSION = "WIR-RUNTIME-SPINE-1.1"
SOURCE_SPINE_2_VERSION = "WIR-RUNTIME-SPINE-2"
SOURCE_SPINE_3_VERSION = "WIR-RUNTIME-SPINE-3"

RUNTIME_SPINE_STATUS = "closed"
NEXT_ROUND = "GENERAL-INGEST / STORAGE-CHECKPOINT"
NEXT_PRIMARY_ROUTE = "general_ingest"
NEXT_PRIMARY_FILE_EXPECTED = "GENERAL-INGEST-1.py"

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


def get_wir_runtime_spine_1_1_dir() -> Path:
    return get_runtime_direct_root() / "wir_runtime_spine_1_1"


def get_spine_1_1_unified_runtime_state_path() -> Path:
    return get_wir_runtime_spine_1_1_dir() / "unified_runtime_state.json"


def get_spine_1_1_artifact_manifest_path() -> Path:
    return get_wir_runtime_spine_1_1_dir() / "runtime_artifact_manifest.json"


def get_spine_1_1_summary_path() -> Path:
    return get_wir_runtime_spine_1_1_dir() / "wir_runtime_spine_1_1_summary.json"


def get_wir_runtime_spine_2_dir() -> Path:
    return get_runtime_direct_root() / "wir_runtime_spine_2"


def get_spine_2_input_batch_manifest_path() -> Path:
    return get_wir_runtime_spine_2_dir() / "input_batch_manifest.json"


def get_spine_2_runtime_batch_state_path() -> Path:
    return get_wir_runtime_spine_2_dir() / "runtime_batch_state.json"


def get_spine_2_summary_path() -> Path:
    return get_wir_runtime_spine_2_dir() / "wir_runtime_spine_2_summary.json"


def get_wir_runtime_spine_3_dir() -> Path:
    return get_runtime_direct_root() / "wir_runtime_spine_3"


def get_spine_3_runtime_state_lifecycle_path() -> Path:
    return get_wir_runtime_spine_3_dir() / "runtime_state_lifecycle.json"


def get_spine_3_runtime_state_next_shell_path() -> Path:
    return get_wir_runtime_spine_3_dir() / "runtime_state_next_shell.json"


def get_spine_3_runtime_lineage_manifest_path() -> Path:
    return get_wir_runtime_spine_3_dir() / "runtime_lineage_manifest.json"


def get_spine_3_summary_path() -> Path:
    return get_wir_runtime_spine_3_dir() / "wir_runtime_spine_3_summary.json"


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
# Clean runtime main entry building
# ============================================================================

def build_clean_runtime_main_entry(
    spine_1_1_runtime_state: Dict[str, Any],
    spine_2_input_batch_manifest: Dict[str, Any],
    spine_2_runtime_batch_state: Dict[str, Any],
    spine_3_runtime_state_lifecycle: Dict[str, Any],
    spine_3_runtime_state_next_shell: Dict[str, Any],
    spine_3_runtime_lineage_manifest: Dict[str, Any]
) -> Dict[str, Any]:
    return {
        "schema_version": "wir_runtime_spine_close_clean_runtime_main_entry_v1",
        "current_version": CURRENT_VERSION,
        
        "runtime_spine_status": "closed",
        "runtime_entry_ready": True,
        
        "active_runtime_state_ref": {
            "path": str(get_spine_3_runtime_state_next_shell_path()),
            "runtime_state_id": spine_3_runtime_state_next_shell.get("runtime_state_id", ""),
            "runtime_stage": spine_3_runtime_state_next_shell.get("runtime_stage", "")
        },
        
        "active_batch_manifest_ref": {
            "path": str(get_spine_2_input_batch_manifest_path()),
            "batch_manifest_id": spine_2_input_batch_manifest.get("batch_manifest_id", "")
        },
        
        "active_batch_state_ref": {
            "path": str(get_spine_2_runtime_batch_state_path()),
            "runtime_batch_state_id": spine_2_runtime_batch_state.get("runtime_batch_state_id", "")
        },
        
        "active_memory_shell_ref": spine_1_1_runtime_state.get("active_memory_shell_ref", {}),
        
        "runtime_lineage_ref": {
            "path": str(get_spine_3_runtime_lineage_manifest_path()),
            "runtime_lineage_id": spine_3_runtime_lineage_manifest.get("runtime_lineage_id", "")
        },
        
        "current_runtime_stage": spine_3_runtime_state_next_shell.get("runtime_stage", ""),
        "next_primary_route": spine_3_runtime_state_next_shell.get("next_primary_route", ""),
        
        "batch_record_count": spine_2_runtime_batch_state.get("pending_record_count", 0),
        "batch_cursor": spine_2_runtime_batch_state.get("batch_cursor", 0),
        "processed_record_count": spine_2_runtime_batch_state.get("processed_record_count", 0),
        "pending_record_count": spine_2_runtime_batch_state.get("pending_record_count", 0),
        
        "full_payload_loaded": False,
        "cursor_advanced": False,
        "record_processed": False,
        "delta_written": False,
        "checkpoint_written": False,
        
        "next_allowed_routes": spine_3_runtime_state_next_shell.get("next_allowed_routes", [])
    }


# ============================================================================
# WIR runtime spine handoff building
# ============================================================================

def build_wir_runtime_spine_handoff(clean_runtime_main_entry: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "schema_version": "wir_runtime_spine_close_handoff_v1",
        "current_version": CURRENT_VERSION,
        
        "handoff_id": "wir_runtime_spine_close_handoff_multi_11026_000001",
        "source_round": "round_3_wir_runtime_spine",
        "handoff_status": "ready",
        
        "source_chain": [
            SOURCE_SCALE_VERSION,
            SOURCE_SPINE_1_1_VERSION,
            SOURCE_SPINE_2_VERSION,
            SOURCE_SPINE_3_VERSION,
            CURRENT_VERSION
        ],
        
        "main_entry_ref": {
            "path": str(get_clean_runtime_main_entry_path()),
            "runtime_entry_ready": clean_runtime_main_entry.get("runtime_entry_ready", False)
        },
        
        "next_round": NEXT_ROUND,
        "next_primary_route": NEXT_PRIMARY_ROUTE,
        "next_primary_file_expected": NEXT_PRIMARY_FILE_EXPECTED,
        
        "required_read_refs": {
            "clean_runtime_main_entry": str(get_clean_runtime_main_entry_path()),
            "input_batch_manifest": str(get_spine_2_input_batch_manifest_path()),
            "runtime_batch_state": str(get_spine_2_runtime_batch_state_path()),
            "runtime_state_next_shell": str(get_spine_3_runtime_state_next_shell_path())
        },
        
        "boundary": {
            "full_payload_loaded": False,
            "cursor_advanced": False,
            "record_processed": False,
            "delta_written": False,
            "checkpoint_written": False
        },
        
        "handoff_ready": True
    }


# ============================================================================
# Summary building
# ============================================================================

def build_wir_runtime_spine_close_summary() -> Dict[str, Any]:
    # Read SPINE-1.1 / SPINE-2 / SPINE-3 products
    spine_1_1_runtime_state_result = load_json(get_spine_1_1_unified_runtime_state_path())
    spine_1_1_artifact_manifest_result = load_json(get_spine_1_1_artifact_manifest_path())
    spine_1_1_summary_result = load_json(get_spine_1_1_summary_path())
    
    spine_2_input_batch_manifest_result = load_json(get_spine_2_input_batch_manifest_path())
    spine_2_runtime_batch_state_result = load_json(get_spine_2_runtime_batch_state_path())
    spine_2_summary_result = load_json(get_spine_2_summary_path())
    
    spine_3_runtime_lifecycle_result = load_json(get_spine_3_runtime_state_lifecycle_path())
    spine_3_runtime_state_next_shell_result = load_json(get_spine_3_runtime_state_next_shell_path())
    spine_3_runtime_lineage_manifest_result = load_json(get_spine_3_runtime_lineage_manifest_path())
    spine_3_summary_result = load_json(get_spine_3_summary_path())
    
    # Check loaded status
    spine_1_1_runtime_state_loaded = spine_1_1_runtime_state_result["loaded"]
    spine_1_1_artifact_manifest_loaded = spine_1_1_artifact_manifest_result["loaded"]
    spine_1_1_summary_loaded = spine_1_1_summary_result["loaded"]
    
    spine_2_input_batch_manifest_loaded = spine_2_input_batch_manifest_result["loaded"]
    spine_2_runtime_batch_state_loaded = spine_2_runtime_batch_state_result["loaded"]
    spine_2_summary_loaded = spine_2_summary_result["loaded"]
    
    spine_3_runtime_lifecycle_loaded = spine_3_runtime_lifecycle_result["loaded"]
    spine_3_runtime_state_next_shell_loaded = spine_3_runtime_state_next_shell_result["loaded"]
    spine_3_runtime_lineage_manifest_loaded = spine_3_runtime_lineage_manifest_result["loaded"]
    spine_3_summary_loaded = spine_3_summary_result["loaded"]
    
    # Check source ready from summaries
    spine_1_1_summary_data = spine_1_1_summary_result.get("data", {})
    spine_1_1_ready = spine_1_1_summary_data.get("wir_runtime_spine_1_1_ready", False)
    
    spine_2_summary_data = spine_2_summary_result.get("data", {})
    spine_2_ready = spine_2_summary_data.get("wir_runtime_spine_2_ready", False)
    
    spine_3_summary_data = spine_3_summary_result.get("data", {})
    spine_3_ready = spine_3_summary_data.get("wir_runtime_spine_3_ready", False)
    
    # Get data from runtime states
    spine_1_1_runtime_state_data = spine_1_1_runtime_state_result.get("data", {})
    spine_2_input_batch_manifest_data = spine_2_input_batch_manifest_result.get("data", {})
    spine_2_runtime_batch_state_data = spine_2_runtime_batch_state_result.get("data", {})
    spine_3_runtime_lifecycle_data = spine_3_runtime_lifecycle_result.get("data", {})
    spine_3_runtime_state_next_shell_data = spine_3_runtime_state_next_shell_result.get("data", {})
    spine_3_runtime_lineage_manifest_data = spine_3_runtime_lineage_manifest_result.get("data", {})
    
    # Build clean runtime main entry
    clean_runtime_main_entry = build_clean_runtime_main_entry(
        spine_1_1_runtime_state_data,
        spine_2_input_batch_manifest_data,
        spine_2_runtime_batch_state_data,
        spine_3_runtime_lifecycle_data,
        spine_3_runtime_state_next_shell_data,
        spine_3_runtime_lineage_manifest_data
    )
    
    # Build WIR runtime spine handoff
    wir_runtime_spine_handoff = build_wir_runtime_spine_handoff(clean_runtime_main_entry)
    
    # Write outputs
    output_dir = get_wir_runtime_spine_close_dir()
    output_dir.mkdir(parents=True, exist_ok=True)
    
    clean_runtime_main_entry_written = write_json(get_clean_runtime_main_entry_path(), clean_runtime_main_entry)
    wir_runtime_spine_handoff_written = write_json(get_wir_runtime_spine_handoff_path(), wir_runtime_spine_handoff)
    
    # Build summary
    summary = {
        "schema_version": "wir_runtime_spine_close_summary_v1",
        "current_version": CURRENT_VERSION,
        "source_profile": SOURCE_PROFILE,
        "wir_runtime_spine_close_ready": False,
        "spine_1_1_ready": spine_1_1_ready,
        "spine_2_ready": spine_2_ready,
        "spine_3_ready": spine_3_ready,
        "spine_1_1_runtime_state_loaded": spine_1_1_runtime_state_loaded,
        "spine_2_input_batch_manifest_loaded": spine_2_input_batch_manifest_loaded,
        "spine_2_runtime_batch_state_loaded": spine_2_runtime_batch_state_loaded,
        "spine_3_runtime_state_next_shell_loaded": spine_3_runtime_state_next_shell_loaded,
        "spine_3_runtime_lineage_manifest_loaded": spine_3_runtime_lineage_manifest_loaded,
        "clean_runtime_main_entry_written": clean_runtime_main_entry_written,
        "wir_runtime_spine_handoff_written": wir_runtime_spine_handoff_written,
        "wir_runtime_spine_close_summary_written": False,
        "runtime_entry_ready": clean_runtime_main_entry.get("runtime_entry_ready", False),
        "handoff_ready": wir_runtime_spine_handoff.get("handoff_ready", False),
        "runtime_spine_status": clean_runtime_main_entry.get("runtime_spine_status", ""),
        "current_runtime_stage": clean_runtime_main_entry.get("current_runtime_stage", ""),
        "next_primary_route": clean_runtime_main_entry.get("next_primary_route", ""),
        "next_round": NEXT_ROUND,
        "next_primary_file_expected": NEXT_PRIMARY_FILE_EXPECTED,
        "batch_record_count": clean_runtime_main_entry.get("batch_record_count", 0),
        "batch_cursor": clean_runtime_main_entry.get("batch_cursor", 0),
        "processed_record_count": clean_runtime_main_entry.get("processed_record_count", 0),
        "pending_record_count": clean_runtime_main_entry.get("pending_record_count", 0),
        "full_payload_loaded": clean_runtime_main_entry.get("full_payload_loaded", False),
        "cursor_advanced": clean_runtime_main_entry.get("cursor_advanced", False),
        "record_processed": clean_runtime_main_entry.get("record_processed", False),
        "delta_written": clean_runtime_main_entry.get("delta_written", False),
        "checkpoint_written": clean_runtime_main_entry.get("checkpoint_written", False),
        "next_allowed_routes": clean_runtime_main_entry.get("next_allowed_routes", []),
        "wir_runtime_spine_close_receipt": "",
    }
    
    # Write summary
    wir_runtime_spine_close_summary_written = write_json(get_wir_runtime_spine_close_summary_path(), summary)
    summary["wir_runtime_spine_close_summary_written"] = wir_runtime_spine_close_summary_written
    
    # Ready check
    wir_runtime_spine_close_ready = (
        spine_1_1_ready == True
        and spine_2_ready == True
        and spine_3_ready == True
        and summary["runtime_entry_ready"] == True
        and summary["handoff_ready"] == True
        and summary["runtime_spine_status"] == "closed"
        and summary["current_runtime_stage"] == "general_ingest_pending"
        and summary["next_primary_route"] == "general_ingest"
        and summary["batch_record_count"] == 11026
        and summary["batch_cursor"] == 0
        and summary["processed_record_count"] == 0
        and summary["pending_record_count"] == 11026
        and summary["full_payload_loaded"] == False
        and summary["cursor_advanced"] == False
        and summary["record_processed"] == False
        and summary["delta_written"] == False
        and summary["checkpoint_written"] == False
        and clean_runtime_main_entry_written == True
        and wir_runtime_spine_handoff_written == True
        and wir_runtime_spine_close_summary_written == True
    )
    
    summary["wir_runtime_spine_close_ready"] = wir_runtime_spine_close_ready
    
    if wir_runtime_spine_close_ready:
        summary["wir_runtime_spine_close_receipt"] = "wir_runtime_spine_close_ready__clean_runtime_main_entry_frozen"
    else:
        summary["wir_runtime_spine_close_receipt"] = "wir_runtime_spine_close_not_ready"
    
    # Re-write summary with updated ready status
    if wir_runtime_spine_close_summary_written:
        write_json(get_wir_runtime_spine_close_summary_path(), summary)
    
    return summary

# ============================================================================
# Print summary
# ============================================================================

def print_wir_runtime_spine_close_summary(summary: Dict[str, Any]) -> None:
    print("=" * 80)
    print("WIR RUNTIME SPINE CLOSE SUMMARY")
    print("=" * 80)
    
    fields = [
        "wir_runtime_spine_close_ready",
        "spine_1_1_ready",
        "spine_2_ready",
        "spine_3_ready",
        "spine_1_1_runtime_state_loaded",
        "spine_2_input_batch_manifest_loaded",
        "spine_2_runtime_batch_state_loaded",
        "spine_3_runtime_state_next_shell_loaded",
        "spine_3_runtime_lineage_manifest_loaded",
        "clean_runtime_main_entry_written",
        "wir_runtime_spine_handoff_written",
        "wir_runtime_spine_close_summary_written",
        "runtime_entry_ready",
        "handoff_ready",
        "runtime_spine_status",
        "current_runtime_stage",
        "next_primary_route",
        "next_round",
        "next_primary_file_expected",
        "batch_record_count",
        "batch_cursor",
        "processed_record_count",
        "pending_record_count",
        "full_payload_loaded",
        "cursor_advanced",
        "record_processed",
        "delta_written",
        "checkpoint_written",
        "next_allowed_routes",
        "wir_runtime_spine_close_receipt",
    ]
    
    for field in fields:
        value = summary.get(field)
        print(f"{field} = {value}")
    
    print("=" * 80)


# ============================================================================
# Main entry
# ============================================================================

if __name__ == "__main__":
    summary = build_wir_runtime_spine_close_summary()
    print_wir_runtime_spine_close_summary(summary)
