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


CURRENT_VERSION = "COMPACT-ARCHIVE-RECALL-close"
CORPUS_SOURCE_ID = "multi_shard_growth_1"
SOURCE_PROFILE = "multi_11026"

SOURCE_COMPACT_VERSION = "COMPACT-ARCHIVE-RECALL-1"
SOURCE_SCHEDULE_VERSION = "COMPACT-RUNTIME-SCHEDULE-1"
SOURCE_RECALL_VERSION = "COMPACT-RECALL-1"


# ============================================================================
# Path helpers
# ============================================================================

def get_artifact_root() -> Path:
    return Path("checkpoints") / CORPUS_SOURCE_ID / SOURCE_PROFILE


def get_runtime_direct_root() -> Path:
    return get_artifact_root() / "runtime_direct_deepening"


def get_compact_archive_recall_1_dir() -> Path:
    return get_runtime_direct_root() / "compact_archive_recall_1"


def get_compact_archive_recall_1_summary_path() -> Path:
    return get_compact_archive_recall_1_dir() / "compact_archive_recall_1_summary.json"


def get_compact_runtime_schedule_1_dir() -> Path:
    return get_runtime_direct_root() / "compact_runtime_schedule_1"


def get_compact_runtime_schedule_1_summary_path() -> Path:
    return get_compact_runtime_schedule_1_dir() / "compact_runtime_schedule_1_summary.json"


def get_compact_recall_1_dir() -> Path:
    return get_runtime_direct_root() / "compact_recall_1"


def get_compact_recall_1_summary_path() -> Path:
    return get_compact_recall_1_dir() / "compact_recall_1_summary.json"


def get_compact_archive_recall_close_dir() -> Path:
    return get_runtime_direct_root() / "compact_archive_recall_close"


def get_compact_archive_recall_close_summary_path() -> Path:
    return get_compact_archive_recall_close_dir() / "compact_archive_recall_close_summary.json"


def get_compact_archive_recall_close_runtime_main_entry_path() -> Path:
    return get_compact_archive_recall_close_dir() / "runtime_main_entry.json"


def get_compact_archive_recall_handoff_path() -> Path:
    return get_compact_archive_recall_close_dir() / "compact_archive_recall_handoff.json"


# ============================================================================
# Completed artifact paths
# ============================================================================

def get_compact_items_path() -> Path:
    return get_compact_archive_recall_1_dir() / "compact_items.json"


def get_compact_manifest_path() -> Path:
    return get_compact_archive_recall_1_dir() / "compact_manifest.json"


def get_runtime_schedule_path() -> Path:
    return get_compact_runtime_schedule_1_dir() / "runtime_schedule.json"


def get_tier_index_path() -> Path:
    return get_compact_runtime_schedule_1_dir() / "tier_index.json"


def get_recall_index_path() -> Path:
    return get_compact_recall_1_dir() / "recall_index.json"


def get_recall_probe_result_path() -> Path:
    return get_compact_recall_1_dir() / "recall_probe_result.json"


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
# Build runtime main entry
# ============================================================================

def build_runtime_main_entry(summary: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "schema_version": "compact_archive_recall_close_runtime_main_entry_v1",
        "current_version": CURRENT_VERSION,
        "runtime_stage": "compact_archive_recall_closed",
        
        "source_compact_version": SOURCE_COMPACT_VERSION,
        "source_schedule_version": SOURCE_SCHEDULE_VERSION,
        "source_recall_version": SOURCE_RECALL_VERSION,
        
        "compact_item_count": 240,
        "active_item_count": 240,
        "slow_item_count": 0,
        "archive_item_count": 0,
        
        "compact_items_ref": {"path": str(get_compact_items_path())},
        "compact_manifest_ref": {"path": str(get_compact_manifest_path())},
        
        "runtime_schedule_ref": {"path": str(get_runtime_schedule_path())},
        "tier_index_ref": {"path": str(get_tier_index_path())},
        
        "recall_index_ref": {"path": str(get_recall_index_path())},
        "recall_probe_result_ref": {"path": str(get_recall_probe_result_path())},
        
        "preview_token_item_count": summary.get("preview_token_item_count", 0),
        "preview_token_index_key_count": summary.get("preview_token_index_key_count", 0),
        "preview_token_source_mode": summary.get("preview_token_source_mode", ""),
        
        "payload_ref_only": True,
        "input_records_loaded": False,
        "memory_shell_rewrite": False,
        "record_reprocessed": False,
        "semantic_model_used": False,
        "embedding_used": False,
        
        "next_primary_route": "record_text_source_normalization",
        "next_primary_file_expected": "RECORD-TEXT-SOURCE-NORMALIZATION-1.py"
    }


# ============================================================================
# Build compact archive recall handoff
# ============================================================================

def build_compact_archive_recall_handoff(summary: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "schema_version": "compact_archive_recall_close_handoff_v1",
        "current_version": CURRENT_VERSION,
        "runtime_stage": "compact_archive_recall_closed",
        
        "closed_chain": [
            "COMPACT-ARCHIVE-RECALL-1",
            "COMPACT-RUNTIME-SCHEDULE-1",
            "COMPACT-RECALL-1"
        ],
        
        "ready_flags": {
            "compact_archive_recall_1_ready": summary.get("compact_archive_recall_1_ready", False),
            "compact_runtime_schedule_1_ready": summary.get("compact_runtime_schedule_1_ready", False),
            "compact_recall_1_ready": summary.get("compact_recall_1_ready", False),
            "compact_archive_recall_close_ready": summary.get("compact_archive_recall_close_ready", False)
        },
        
        "runtime_refs": {
            "runtime_main_entry": str(get_compact_archive_recall_close_runtime_main_entry_path()),
            "compact_items": str(get_compact_items_path()),
            "runtime_schedule": str(get_runtime_schedule_path()),
            "tier_index": str(get_tier_index_path()),
            "recall_index": str(get_recall_index_path()),
            "recall_probe_result": str(get_recall_probe_result_path())
        },
        
        "next_primary_route": "record_text_source_normalization",
        "next_primary_file_expected": "RECORD-TEXT-SOURCE-NORMALIZATION-1.py"
    }


# ============================================================================
# Build summary
# ============================================================================

def build_compact_archive_recall_close_summary() -> Dict[str, Any]:
    # Read three source summaries
    compact_archive_recall_1_summary_result = load_json(get_compact_archive_recall_1_summary_path())
    compact_runtime_schedule_1_summary_result = load_json(get_compact_runtime_schedule_1_summary_path())
    compact_recall_1_summary_result = load_json(get_compact_recall_1_summary_path())
    
    # Check loaded status
    compact_archive_recall_1_summary_loaded = compact_archive_recall_1_summary_result["loaded"]
    compact_runtime_schedule_1_summary_loaded = compact_runtime_schedule_1_summary_result["loaded"]
    compact_recall_1_summary_loaded = compact_recall_1_summary_result["loaded"]
    
    # Get summary data
    compact_archive_recall_1_data = compact_archive_recall_1_summary_result.get("data", {})
    compact_runtime_schedule_1_data = compact_runtime_schedule_1_summary_result.get("data", {})
    compact_recall_1_data = compact_recall_1_summary_result.get("data", {})
    
    # Extract ready flags
    compact_archive_recall_1_ready = compact_archive_recall_1_data.get("compact_archive_recall_1_ready", False)
    compact_runtime_schedule_1_ready = compact_runtime_schedule_1_data.get("compact_runtime_schedule_1_ready", False)
    compact_recall_1_ready = compact_recall_1_data.get("compact_recall_1_ready", False)
    
    # Extract item counts (from any of the three summaries, they should be consistent)
    compact_item_count = compact_recall_1_data.get("compact_item_count", 0)
    active_item_count = compact_recall_1_data.get("active_item_count", 0)
    slow_item_count = compact_recall_1_data.get("slow_item_count", 0)
    archive_item_count = compact_recall_1_data.get("archive_item_count", 0)
    
    # Extract runtime schedule and tier index status
    runtime_schedule_ready = compact_runtime_schedule_1_data.get("runtime_schedule_ready", False)
    tier_index_ready = compact_runtime_schedule_1_data.get("tier_index_ready", False)
    
    # Extract recall index status
    recall_index_ready = compact_recall_1_data.get("recall_index_ready", False)
    recall_probe_ready = compact_recall_1_data.get("recall_probe_ready", False)
    
    # Extract preview token stats
    preview_token_item_count = compact_recall_1_data.get("preview_token_item_count", 0)
    preview_token_index_key_count = compact_recall_1_data.get("preview_token_index_key_count", 0)
    preview_token_source_mode = compact_recall_1_data.get("preview_token_source_mode", "")
    
    # Extract constraint flags
    compact_payload_ref_only = compact_archive_recall_1_data.get("payload_ref_only", False)
    schedule_payload_ref_only = compact_runtime_schedule_1_data.get("payload_ref_only", False)
    
    payload_ref_only = (
        compact_payload_ref_only == True and
        schedule_payload_ref_only == True
    )
    
    input_records_loaded = compact_recall_1_data.get("input_records_loaded", False)
    memory_shell_rewrite = compact_recall_1_data.get("memory_shell_rewrite", False)
    record_reprocessed = compact_recall_1_data.get("record_reprocessed", False)
    semantic_model_used = compact_recall_1_data.get("semantic_model_used", False)
    embedding_used = compact_recall_1_data.get("embedding_used", False)
    
    # Read completed artifacts
    compact_items_result = load_json(get_compact_items_path())
    compact_manifest_result = load_json(get_compact_manifest_path())
    runtime_schedule_result = load_json(get_runtime_schedule_path())
    tier_index_result = load_json(get_tier_index_path())
    recall_index_result = load_json(get_recall_index_path())
    recall_probe_result_result = load_json(get_recall_probe_result_path())
    
    compact_items_loaded = compact_items_result["loaded"]
    compact_manifest_loaded = compact_manifest_result["loaded"]
    runtime_schedule_loaded = runtime_schedule_result["loaded"]
    tier_index_loaded = tier_index_result["loaded"]
    recall_index_loaded = recall_index_result["loaded"]
    recall_probe_result_loaded = recall_probe_result_result["loaded"]
    
    # Build initial summary with ready=False
    summary = {
        "compact_archive_recall_close_ready": False,
        
        "compact_archive_recall_1_ready": compact_archive_recall_1_ready,
        "compact_runtime_schedule_1_ready": compact_runtime_schedule_1_ready,
        "compact_recall_1_ready": compact_recall_1_ready,
        
        "compact_item_count": compact_item_count,
        "active_item_count": active_item_count,
        "slow_item_count": slow_item_count,
        "archive_item_count": archive_item_count,
        
        "runtime_schedule_ready": runtime_schedule_ready,
        "tier_index_ready": tier_index_ready,
        "recall_index_ready": recall_index_ready,
        "recall_probe_ready": recall_probe_ready,
        
        "preview_token_item_count": preview_token_item_count,
        "preview_token_index_key_count": preview_token_index_key_count,
        "preview_token_source_mode": preview_token_source_mode,
        
        "compact_payload_ref_only": compact_payload_ref_only,
        "schedule_payload_ref_only": schedule_payload_ref_only,
        "payload_ref_only": payload_ref_only,
        
        "input_records_loaded": input_records_loaded,
        "memory_shell_rewrite": memory_shell_rewrite,
        "record_reprocessed": record_reprocessed,
        "semantic_model_used": semantic_model_used,
        "embedding_used": embedding_used,
        
        "compact_items_loaded": compact_items_loaded,
        "compact_manifest_loaded": compact_manifest_loaded,
        "runtime_schedule_loaded": runtime_schedule_loaded,
        "tier_index_loaded": tier_index_loaded,
        "recall_index_loaded": recall_index_loaded,
        "recall_probe_result_loaded": recall_probe_result_loaded,
        
        "runtime_main_entry_written": False,
        "compact_archive_recall_handoff_written": False,
        "runtime_entry_ready": False,
        "handoff_ready": False,
        
        "next_primary_route": "record_text_source_normalization",
        "next_primary_file_expected": "RECORD-TEXT-SOURCE-NORMALIZATION-1.py",
        
        "compact_archive_recall_close_summary_written": False,
        "compact_archive_recall_close_receipt": "compact_archive_recall_close_not_ready"
    }
    
    # Check ready conditions (before writing runtime_main_entry and handoff)
    compact_archive_recall_close_ready = (
        compact_archive_recall_1_ready == True and
        compact_runtime_schedule_1_ready == True and
        compact_recall_1_ready == True and
        
        compact_item_count == 240 and
        active_item_count == 240 and
        slow_item_count == 0 and
        archive_item_count == 0 and
        
        runtime_schedule_ready == True and
        tier_index_ready == True and
        recall_index_ready == True and
        recall_probe_ready == True and
        
        preview_token_item_count == 240 and
        preview_token_index_key_count > 0 and
        
        payload_ref_only == True and
        input_records_loaded == False and
        memory_shell_rewrite == False and
        record_reprocessed == False and
        semantic_model_used == False and
        embedding_used == False and
        
        compact_items_loaded == True and
        compact_manifest_loaded == True and
        runtime_schedule_loaded == True and
        tier_index_loaded == True and
        recall_index_loaded == True and
        recall_probe_result_loaded == True
    )
    
    # Update summary based on ready status (before writing files)
    summary["compact_archive_recall_close_ready"] = compact_archive_recall_close_ready
    if compact_archive_recall_close_ready:
        summary["compact_archive_recall_close_receipt"] = "compact_archive_recall_close_ready__compact_schedule_recall_chain_closed"
    
    # Now write runtime main entry and handoff (after ready is calculated)
    runtime_main_entry = build_runtime_main_entry(summary)
    runtime_main_entry_written = write_json(get_compact_archive_recall_close_runtime_main_entry_path(), runtime_main_entry)
    runtime_entry_ready = runtime_main_entry_written
    
    handoff = build_compact_archive_recall_handoff(summary)
    compact_archive_recall_handoff_written = write_json(get_compact_archive_recall_handoff_path(), handoff)
    handoff_ready = compact_archive_recall_handoff_written
    
    # Update summary with written status
    summary["runtime_main_entry_written"] = runtime_main_entry_written
    summary["compact_archive_recall_handoff_written"] = compact_archive_recall_handoff_written
    summary["runtime_entry_ready"] = runtime_entry_ready
    summary["handoff_ready"] = handoff_ready
    
    # Write summary file
    close_dir = get_compact_archive_recall_close_dir()
    close_dir.mkdir(parents=True, exist_ok=True)
    
    compact_archive_recall_close_summary_written = write_json(get_compact_archive_recall_close_summary_path(), summary)
    summary["compact_archive_recall_close_summary_written"] = compact_archive_recall_close_summary_written
    
    return summary


# ============================================================================
# Print summary
# ============================================================================

def print_compact_archive_recall_close_summary(summary: Dict[str, Any]) -> None:
    print("=" * 80)
    print("COMPACT ARCHIVE RECALL CLOSE SUMMARY")
    print("=" * 80)
    
    fields = [
        "compact_archive_recall_close_ready",
        
        "compact_archive_recall_1_ready",
        "compact_runtime_schedule_1_ready",
        "compact_recall_1_ready",
        
        "compact_item_count",
        "active_item_count",
        "slow_item_count",
        "archive_item_count",
        
        "runtime_schedule_ready",
        "tier_index_ready",
        "recall_index_ready",
        "recall_probe_ready",
        
        "preview_token_item_count",
        "preview_token_index_key_count",
        "preview_token_source_mode",
        
        "compact_payload_ref_only",
        "schedule_payload_ref_only",
        "payload_ref_only",
        
        "input_records_loaded",
        "memory_shell_rewrite",
        "record_reprocessed",
        "semantic_model_used",
        "embedding_used",
        
        "compact_items_loaded",
        "compact_manifest_loaded",
        "runtime_schedule_loaded",
        "tier_index_loaded",
        "recall_index_loaded",
        "recall_probe_result_loaded",
        
        "runtime_main_entry_written",
        "compact_archive_recall_handoff_written",
        "runtime_entry_ready",
        "handoff_ready",
        
        "next_primary_route",
        "next_primary_file_expected",
        
        "compact_archive_recall_close_summary_written",
        "compact_archive_recall_close_receipt",
    ]
    
    for field in fields:
        value = summary.get(field)
        print(f"{field} = {value}")
    
    print("=" * 80)


# ============================================================================
# Main entry
# ============================================================================

if __name__ == "__main__":
    summary = build_compact_archive_recall_close_summary()
    print_compact_archive_recall_close_summary(summary)
