# ============================================================================
# INCREMENTAL-RUNTIME-DIRECT-close-2
# ============================================================================
#
# Second-stage Frozen Handoff 版本。
#
# 边界：
# - 不 import SCALE-EXPANSION-1.1.2.py
# - 不调用 full mainline
# - 不读取 full corpus input
# - 只做 second-stage frozen handoff
# - 读取 close-1 的 close summary / receipt 和最终 memory shell
# - 生成后续工程读取入口
#
# 输出：
# - second_stage_frozen_manifest.json
# - second_stage_frozen_receipt.json
# - incremental_runtime_direct_close_2_summary.json
# ============================================================================

CURRENT_VERSION = "INCREMENTAL-RUNTIME-DIRECT-close-2"
CORPUS_SOURCE_ID = "multi_shard_growth_1"
SOURCE_PROFILE = "multi_11026"

from pathlib import Path
import json
from typing import Dict, Any


# ============================================================================
# Path functions
# ============================================================================

def get_artifact_root() -> Path:
    return Path("checkpoints") / CORPUS_SOURCE_ID / SOURCE_PROFILE


def get_runtime_direct_root() -> Path:
    return get_artifact_root() / "runtime_direct_deepening"


def get_close_1_dir() -> Path:
    return get_runtime_direct_root() / "incremental_runtime_direct_close_1"


def get_close_2_dir() -> Path:
    return get_runtime_direct_root() / "incremental_runtime_direct_close_2"


def get_close_1_summary_path() -> Path:
    return get_close_1_dir() / "second_stage_runtime_direct_close_summary.json"


def get_close_1_receipt_path() -> Path:
    return get_close_1_dir() / "runtime_direct_second_stage_receipt.json"


def get_incremental_structure_memory_shell_path() -> Path:
    return get_runtime_direct_root() / "incremental_runtime_direct_8" / "incremental_structure_memory_shell.json"


def get_incremental_memory_write_report_path() -> Path:
    return get_runtime_direct_root() / "incremental_runtime_direct_8" / "incremental_memory_write_report.json"


def get_frozen_manifest_path() -> Path:
    return get_close_2_dir() / "second_stage_frozen_manifest.json"


def get_frozen_receipt_path() -> Path:
    return get_close_2_dir() / "second_stage_frozen_receipt.json"


def get_close_2_summary_path() -> Path:
    return get_close_2_dir() / "incremental_runtime_direct_close_2_summary.json"


# ============================================================================
# JSON helper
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


# ============================================================================
# Frozen manifest building
# ============================================================================

def build_second_stage_frozen_manifest(
    close_1_summary: Dict[str, Any],
    close_1_receipt: Dict[str, Any],
    final_memory_shell: Dict[str, Any],
) -> Dict[str, Any]:
    return {
        "schema_version": "second_stage_frozen_manifest_v1",
        "current_version": CURRENT_VERSION,
        "source_profile": SOURCE_PROFILE,
        "second_stage_status": "frozen_minimal_runtime_direct",
        "second_stage_chain_closed": close_1_summary.get("second_stage_chain_closed", False),
        "final_artifact_root": str(get_runtime_direct_root()),
        "final_memory_shell_path": str(get_incremental_structure_memory_shell_path()),
        "final_memory_report_path": str(get_incremental_memory_write_report_path()),
        "final_memory_shell_write_mode": final_memory_shell.get("memory_shell_write_mode", ""),
        "final_memory_item_count": final_memory_shell.get("incremental_memory_item_count", 0),
        "runtime_entry_manifest": {
            "close_1_summary": str(get_close_1_summary_path()),
            "close_1_receipt": str(get_close_1_receipt_path()),
            "incremental_structure_memory_shell": str(get_incremental_structure_memory_shell_path()),
            "incremental_memory_write_report": str(get_incremental_memory_write_report_path()),
        },
        "handoff_contract": {
            "resume_from": "incremental_structure_memory_shell",
            "memory_shell_write_mode": "shell_only",
            "ready_for": "semantic_line_or_larger_shard_line",
        },
        "next_route": "new_semantic_line_or_larger_shard_line",
    }


# ============================================================================
# Frozen receipt building
# ============================================================================

def build_second_stage_frozen_receipt(frozen_manifest: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "schema_version": "second_stage_frozen_receipt_v1",
        "current_version": CURRENT_VERSION,
        "source_profile": SOURCE_PROFILE,
        "second_stage_frozen": True,
        "second_stage_status": frozen_manifest["second_stage_status"],
        "resume_from": frozen_manifest["handoff_contract"]["resume_from"],
        "final_memory_shell_path": frozen_manifest["final_memory_shell_path"],
        "final_memory_shell_write_mode": frozen_manifest["final_memory_shell_write_mode"],
        "final_memory_item_count": frozen_manifest["final_memory_item_count"],
        "next_route": frozen_manifest["next_route"],
    }


# ============================================================================
# Write artifacts
# ============================================================================

def write_close_2_artifacts(
    close_2_summary: Dict[str, Any],
    frozen_manifest: Dict[str, Any],
    frozen_receipt: Dict[str, Any],
) -> Dict[str, Any]:
    result = {
        "frozen_manifest_written": False,
        "frozen_receipt_written": False,
        "close_2_summary_written": False,
        "write_errors": [],
    }
    
    output_dir = get_close_2_dir()
    output_dir.mkdir(parents=True, exist_ok=True)
    
    manifest_path = get_frozen_manifest_path()
    receipt_path = get_frozen_receipt_path()
    summary_path = get_close_2_summary_path()
    
    try:
        with manifest_path.open("w", encoding="utf-8") as f:
            json.dump(frozen_manifest, f, ensure_ascii=False, indent=2)
        result["frozen_manifest_written"] = True
    except Exception as exc:
        result["write_errors"].append(f"manifest_write_error: {repr(exc)}")
    
    try:
        with receipt_path.open("w", encoding="utf-8") as f:
            json.dump(frozen_receipt, f, ensure_ascii=False, indent=2)
        result["frozen_receipt_written"] = True
    except Exception as exc:
        result["write_errors"].append(f"receipt_write_error: {repr(exc)}")
    
    try:
        with summary_path.open("w", encoding="utf-8") as f:
            json.dump(close_2_summary, f, ensure_ascii=False, indent=2)
        result["close_2_summary_written"] = True
    except Exception as exc:
        result["write_errors"].append(f"summary_write_error: {repr(exc)}")
    
    return result


# ============================================================================
# Summary building
# ============================================================================

def build_incremental_runtime_direct_close_2_summary() -> Dict[str, Any]:
    # Load close-1 artifacts
    close_1_summary_result = load_json(get_close_1_summary_path())
    close_1_receipt_result = load_json(get_close_1_receipt_path())
    
    # Load final memory shell and report
    final_shell_result = load_json(get_incremental_structure_memory_shell_path())
    final_report_result = load_json(get_incremental_memory_write_report_path())
    
    close_1_summary_loaded = close_1_summary_result["loaded"]
    close_1_receipt_loaded = close_1_receipt_result["loaded"]
    final_memory_shell_loaded = final_shell_result["loaded"]
    final_memory_report_loaded = final_report_result["loaded"]
    
    close_1_summary_data = close_1_summary_result["data"]
    final_memory_shell_data = final_shell_result["data"]
    
    second_stage_chain_closed = close_1_summary_data.get("second_stage_chain_closed", False)
    final_memory_shell_write_mode = final_memory_shell_data.get("memory_shell_write_mode", "")
    final_memory_item_count = final_memory_shell_data.get("incremental_memory_item_count", 0)
    
    # Build frozen manifest and receipt
    frozen_manifest = build_second_stage_frozen_manifest(
        close_1_summary_data,
        close_1_receipt_result["data"],
        final_memory_shell_data,
    )
    
    frozen_receipt = build_second_stage_frozen_receipt(frozen_manifest)
    
    frozen_manifest_ready = (
        close_1_summary_loaded
        and close_1_receipt_loaded
        and final_memory_shell_loaded
        and final_memory_report_loaded
        and second_stage_chain_closed
        and (final_memory_shell_write_mode == "shell_only")
        and (final_memory_item_count > 0)
    )
    
    # Write artifacts
    close_2_summary = {
        "schema_version": "second_stage_frozen_handoff_summary_v1",
        "current_version": CURRENT_VERSION,
        "source_profile": SOURCE_PROFILE,
        "incremental_runtime_direct_close_2_ready": False,
        "close_1_summary_loaded": close_1_summary_loaded,
        "close_1_receipt_loaded": close_1_receipt_loaded,
        "final_memory_shell_loaded": final_memory_shell_loaded,
        "final_memory_report_loaded": final_memory_report_loaded,
        "second_stage_chain_closed": second_stage_chain_closed,
        "final_memory_shell_write_mode": final_memory_shell_write_mode,
        "final_memory_item_count": final_memory_item_count,
        "frozen_manifest_ready": frozen_manifest_ready,
        "frozen_manifest_written": False,
        "frozen_receipt_written": False,
        "close_2_summary_written": False,
        "second_stage_frozen_status": "frozen_minimal_runtime_direct",
        "next_route": "new_semantic_line_or_larger_shard_line",
        "incremental_runtime_direct_close_2_receipt": "",
    }
    
    write_result = write_close_2_artifacts(close_2_summary, frozen_manifest, frozen_receipt)
    
    close_2_summary["frozen_manifest_written"] = write_result["frozen_manifest_written"]
    close_2_summary["frozen_receipt_written"] = write_result["frozen_receipt_written"]
    close_2_summary["close_2_summary_written"] = write_result["close_2_summary_written"]
    
    # Ready check
    incremental_runtime_direct_close_2_ready = (
        close_1_summary_loaded
        and close_1_receipt_loaded
        and final_memory_shell_loaded
        and final_memory_report_loaded
        and second_stage_chain_closed
        and (final_memory_shell_write_mode == "shell_only")
        and (final_memory_item_count > 0)
        and write_result["frozen_manifest_written"]
        and write_result["frozen_receipt_written"]
        and write_result["close_2_summary_written"]
    )
    
    close_2_summary["incremental_runtime_direct_close_2_ready"] = incremental_runtime_direct_close_2_ready
    
    if incremental_runtime_direct_close_2_ready:
        close_2_summary["incremental_runtime_direct_close_2_receipt"] = (
            "incremental_runtime_direct_close_2_ready__second_stage_frozen"
        )
    else:
        close_2_summary["incremental_runtime_direct_close_2_receipt"] = (
            "incremental_runtime_direct_close_2_not_ready"
        )
    
    # Re-write summary with updated ready status
    if write_result["close_2_summary_written"]:
        summary_path = get_close_2_summary_path()
        try:
            with summary_path.open("w", encoding="utf-8") as f:
                json.dump(close_2_summary, f, ensure_ascii=False, indent=2)
        except Exception:
            pass  # Ignore re-write errors
    
    return close_2_summary


# ============================================================================
# Print summary
# ============================================================================

def print_incremental_runtime_direct_close_2_summary(summary: Dict[str, Any]) -> None:
    print("=" * 80)
    print("INCREMENTAL RUNTIME DIRECT CLOSE 2 SUMMARY")
    print("=" * 80)
    
    fields = [
        "incremental_runtime_direct_close_2_ready",
        "close_1_summary_loaded",
        "close_1_receipt_loaded",
        "final_memory_shell_loaded",
        "final_memory_report_loaded",
        "second_stage_chain_closed",
        "final_memory_shell_write_mode",
        "final_memory_item_count",
        "frozen_manifest_ready",
        "frozen_manifest_written",
        "frozen_receipt_written",
        "close_2_summary_written",
        "second_stage_frozen_status",
        "next_route",
        "incremental_runtime_direct_close_2_receipt",
    ]
    
    for field in fields:
        value = summary.get(field)
        print(f"{field} = {value}")
    
    print("=" * 80)
    
    if summary.get("write_errors"):
        print("Write errors:")
        for error in summary.get("write_errors", []):
            print(f"  - {error}")
        print("=" * 80)


# ============================================================================
# Main entry
# ============================================================================

if __name__ == "__main__":
    summary = build_incremental_runtime_direct_close_2_summary()
    print_incremental_runtime_direct_close_2_summary(summary)
