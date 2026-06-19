"""Detached Windows launcher for the M6b-ENTRY-1 probe.

This module is orchestration only. It does not change probe defaults, resume
rules, cohort eligibility, verdicts, or fingerprints, and is deliberately not
part of ``weilan.lab.run_all``.

The probe is created through WMI's Win32_Process.Create so it does not inherit
the calling agent's Windows job object. A generated PowerShell wrapper writes
stdout/stderr directly to files and records the eventual exit code.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence

from weilan.lab.m6b_entry1_probe import (
    CLOSED_CLASS_FINGERPRINT,
    COHORT_FILTER_FINGERPRINT,
    OUTPUT_PATH,
)
from weilan.memory.store import DEFAULT_STORE_PATH


REPO_ROOT = Path(__file__).resolve().parents[2]
MEMORY_STORE = REPO_ROOT / "memory_store"
WORK_DIR = DEFAULT_STORE_PATH.parent / "m6b_entry1_work"
MANIFEST_PATH = MEMORY_STORE / "m6b_entry1_run_manifest.json"
PROBE_MODULE = "weilan.lab.m6b_entry1_probe"
PROBE_COMMAND_MARKER = f"-m {PROBE_MODULE}"
POWERSHELL = (
    Path(os.environ.get("SystemRoot", r"C:\Windows"))
    / "System32"
    / "WindowsPowerShell"
    / "v1.0"
    / "powershell.exe"
)


class LauncherError(RuntimeError):
    """A safe launcher refusal or a detached-start failure."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S_%f")


def _ps_single_quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _run_powershell(script: str, *, timeout: int = 30) -> str:
    completed = subprocess.run(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            script,
        ],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip()
        raise LauncherError(
            f"PowerShell/CIM command failed ({completed.returncode}): {detail}"
        )
    return completed.stdout.strip()


def _query_processes() -> List[Dict[str, object]]:
    script = r"""
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()
$rows = Get-CimInstance Win32_Process |
  Select-Object ProcessId, ParentProcessId, Name, CreationDate, CommandLine
if ($null -eq $rows) { '[]' } else { @($rows) | ConvertTo-Json -Compress -Depth 3 }
"""
    raw = _run_powershell(script)
    if not raw:
        return []
    parsed = json.loads(raw)
    return parsed if isinstance(parsed, list) else [parsed]


def find_probe_processes(
    processes: Optional[Iterable[Dict[str, object]]] = None,
) -> List[Dict[str, object]]:
    """Find actual Python probe processes by command line, not process name alone."""

    matches: List[Dict[str, object]] = []
    for process in processes if processes is not None else _query_processes():
        name = str(process.get("Name") or "").lower()
        command = str(process.get("CommandLine") or "")
        normalized = " ".join(command.split())
        is_python = (
            name.startswith("python")
            or name == "py.exe"
            or name == Path(sys.executable).name.lower()
        )
        if is_python and (
            PROBE_COMMAND_MARKER in normalized
            or "m6b_entry1_probe.py" in normalized
        ):
            matches.append(process)
    return sorted(matches, key=lambda row: int(row.get("ProcessId") or 0))


def _probe_args(args: argparse.Namespace) -> List[str]:
    result: List[str] = []
    if args.resume:
        result.append("--resume")
    if args.milestones is not None:
        result.extend(["--milestones", args.milestones])
    if args.bucket is not None:
        result.extend(["--bucket", str(args.bucket)])
    if args.lock_at is not None:
        result.extend(["--lock-at", str(args.lock_at)])
    return result


def _paths_for_run() -> Dict[str, Path]:
    stamp = _timestamp()
    prefix = MEMORY_STORE / f"m6b_entry1_{stamp}"
    return {
        "log_path": Path(f"{prefix}.out.log"),
        "err_log_path": Path(f"{prefix}.err.log"),
        "exit_code_path": Path(f"{prefix}.exit_code.txt"),
        "wrapper_path": Path(f"{prefix}.wrapper.ps1"),
    }


def _wrapper_text(
    probe_command: Sequence[str],
    log_path: Path,
    err_log_path: Path,
    exit_code_path: Path,
) -> str:
    executable = _ps_single_quote(probe_command[0])
    arguments = _ps_single_quote(subprocess.list2cmdline(probe_command[1:]))
    return "\n".join(
        [
            "$ErrorActionPreference = 'Stop'",
            f"Set-Location -LiteralPath {_ps_single_quote(str(REPO_ROOT))}",
            (
                f"$process = Start-Process -FilePath {executable} "
                f"-ArgumentList {arguments} "
                f"-WorkingDirectory {_ps_single_quote(str(REPO_ROOT))} "
                f"-RedirectStandardOutput {_ps_single_quote(str(log_path))} "
                f"-RedirectStandardError {_ps_single_quote(str(err_log_path))} "
                "-NoNewWindow -Wait -PassThru"
            ),
            "$probeExitCode = $process.ExitCode",
            (
                "[System.IO.File]::WriteAllText("
                f"{_ps_single_quote(str(exit_code_path))}, "
                "[string]$probeExitCode, "
                "[System.Text.UTF8Encoding]::new($false))"
            ),
            "exit $probeExitCode",
            "",
        ]
    )


def _wmi_command(wrapper_path: Path) -> str:
    return subprocess.list2cmdline(
        [
            str(POWERSHELL),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(wrapper_path),
        ]
    )


def _create_via_wmi(command_line: str, current_directory: Path) -> int:
    script = "\n".join(
        [
            "[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new()",
            f"$commandLine = {_ps_single_quote(command_line)}",
            f"$currentDirectory = {_ps_single_quote(str(current_directory))}",
            (
                "$result = Invoke-CimMethod -ClassName Win32_Process "
                "-MethodName Create "
                "-Arguments @{CommandLine=$commandLine; "
                "CurrentDirectory=$currentDirectory}"
            ),
            "$result | Select-Object ReturnValue, ProcessId | "
            "ConvertTo-Json -Compress",
        ]
    )
    raw = _run_powershell(script)
    result = json.loads(raw)
    return_value = int(result.get("ReturnValue", -1))
    if return_value != 0:
        raise LauncherError(
            f"Win32_Process.Create failed with ReturnValue={return_value}"
        )
    return int(result["ProcessId"])


def _wait_for_probe_pid(
    existing_pids: Sequence[int], wrapper_pid: int, timeout: float = 15.0
) -> int:
    deadline = time.monotonic() + timeout
    existing = set(existing_pids)
    while time.monotonic() < deadline:
        matches = find_probe_processes()
        new_matches = [
            row
            for row in matches
            if int(row.get("ProcessId") or 0) not in existing
        ]
        if new_matches:
            return int(new_matches[-1]["ProcessId"])
        time.sleep(0.25)
    raise LauncherError(
        "WMI wrapper started but no new m6b_entry1_probe Python process appeared "
        f"within {timeout:.0f}s (wrapper pid={wrapper_pid})"
    )


def _atomic_write_json(path: Path, payload: Dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def _read_exit_code(path: Path) -> Optional[int]:
    try:
        return int(path.read_text(encoding="utf-8").strip())
    except (FileNotFoundError, ValueError):
        return None


def _read_manifest() -> Optional[Dict[str, object]]:
    try:
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def _render_process(process: Dict[str, object]) -> str:
    return (
        f"pid={process.get('ProcessId')} ppid={process.get('ParentProcessId')} "
        f"created={process.get('CreationDate')} command={process.get('CommandLine')}"
    )


def command_status(label: str = "status") -> int:
    matches = find_probe_processes()
    print(f"{label}: active_probe_processes={len(matches)}")
    for process in matches:
        print(f"  {_render_process(process)}")

    manifest = _read_manifest()
    if manifest is None:
        print(f"manifest: missing ({MANIFEST_PATH})")
        return 0

    exit_path = Path(str(manifest["exit_code_path"]))
    exit_code = _read_exit_code(exit_path)
    manifest_pid = int(manifest.get("pid") or 0)
    active_pids = {int(row.get("ProcessId") or 0) for row in matches}
    if manifest_pid in active_pids:
        run_state = "running"
    elif exit_code is None:
        run_state = "not-running-no-exit-code"
    elif exit_code == 0:
        run_state = "completed"
    else:
        run_state = "failed"
    print(
        f"manifest: state={run_state} pid={manifest_pid} "
        f"exit_code={exit_code} path={MANIFEST_PATH}"
    )
    print(f"  stdout={manifest.get('log_path')}")
    print(f"  stderr={manifest.get('err_log_path')}")
    return 0


def command_start(args: argparse.Namespace) -> int:
    existing = find_probe_processes()
    existing_pids = [int(row.get("ProcessId") or 0) for row in existing]
    paths = _paths_for_run()
    probe_command = [
        str(Path(sys.executable).resolve()),
        "-u",
        "-m",
        PROBE_MODULE,
        *_probe_args(args),
    ]
    wrapper_text = _wrapper_text(
        probe_command,
        paths["log_path"],
        paths["err_log_path"],
        paths["exit_code_path"],
    )
    detached_command = _wmi_command(paths["wrapper_path"])

    print("mechanism: WMI Win32_Process.Create (WMI Provider Host)")
    print(f"probe_command: {subprocess.list2cmdline(probe_command)}")
    print(f"detached_command: {detached_command}")
    print(f"work_dir: {WORK_DIR}")
    print(f"output_path: {(REPO_ROOT / OUTPUT_PATH).resolve()}")
    print(f"stdout: {paths['log_path']}")
    print(f"stderr: {paths['err_log_path']}")
    print(f"exit_code: {paths['exit_code_path']}")
    print(f"manifest: {MANIFEST_PATH}")

    if existing:
        print("existing probe process(es):")
        for process in existing:
            print(f"  {_render_process(process)}")
        if not args.force:
            if args.dry_run:
                print(
                    "dry-run: a real start would be refused; wait for the current "
                    "run, use --resume after it stops, or explicitly use --force"
                )
                return 0
            raise LauncherError(
                "refusing concurrent access to m6b_entry1_work/output; wait for "
                "the current run, use --resume after it stops, or explicitly "
                "use --force"
            )

    if args.dry_run:
        print("dry-run: no files written and no process started")
        return 0

    MEMORY_STORE.mkdir(parents=True, exist_ok=True)
    # Windows PowerShell 5.1 interprets BOM-less UTF-8 scripts as the current
    # ANSI code page. The wrapper contains the repository's Chinese path.
    paths["wrapper_path"].write_text(wrapper_text, encoding="utf-8-sig")
    wrapper_pid = _create_via_wmi(detached_command, REPO_ROOT)
    manifest: Dict[str, object] = {
        "version": "m6b_entry1_detached_launcher.v1",
        "mechanism": "wmi_win32_process_create",
        "pid": None,
        "wrapper_pid": wrapper_pid,
        "start_time": _utc_now(),
        "command": probe_command,
        "detached_command": detached_command,
        "work_dir": str(WORK_DIR.resolve()),
        "output_path": str((REPO_ROOT / OUTPUT_PATH).resolve()),
        "log_path": str(paths["log_path"].resolve()),
        "err_log_path": str(paths["err_log_path"].resolve()),
        "exit_code_path": str(paths["exit_code_path"].resolve()),
        "wrapper_path": str(paths["wrapper_path"].resolve()),
        "probe_fingerprints": {
            "closed_class_fingerprint": CLOSED_CLASS_FINGERPRINT,
            "cohort_filter_fingerprint": COHORT_FILTER_FINGERPRINT,
        },
    }
    _atomic_write_json(MANIFEST_PATH, manifest)
    try:
        probe_pid = _wait_for_probe_pid(existing_pids, wrapper_pid)
    except Exception:
        print(
            f"warning: wrapper pid={wrapper_pid}; inspect logs and process list",
            file=sys.stderr,
        )
        raise

    manifest["pid"] = probe_pid
    _atomic_write_json(MANIFEST_PATH, manifest)
    print(f"started: pid={probe_pid} wrapper_pid={wrapper_pid}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run M6b-ENTRY-1 outside the current agent job tree."
    )
    subparsers = parser.add_subparsers(dest="command")

    start = subparsers.add_parser("start", help="start the detached probe")
    start.add_argument("--dry-run", action="store_true")
    start.add_argument("--force", action="store_true")
    start.add_argument("--resume", action="store_true")
    start.add_argument("--milestones")
    start.add_argument("--bucket", type=int)
    start.add_argument("--lock-at", type=int)

    subparsers.add_parser("status", help="show matching probe processes")
    subparsers.add_parser(
        "stop-check", help="report matching processes without stopping them"
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    if not raw or raw[0].startswith("-"):
        raw.insert(0, "start")
    args = build_parser().parse_args(raw)
    try:
        if args.command == "status":
            return command_status()
        if args.command == "stop-check":
            print("stop-check is read-only; no process will be terminated")
            return command_status(label="stop-check")
        return command_start(args)
    except LauncherError as failure:
        print(f"ERROR: {failure}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
