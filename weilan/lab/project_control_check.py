"""Project-control verifier: the current-action signpost gets machine guards.

`PROJECT_CONTROL.json` (repo root) is the thin routing signpost a cold-start
agent reads to learn the current station / status / predecessor / successor /
which names may not be current / where the authoritative spec and entry check
live. It is NOT a sixth ledger — it carries routing only, never experiment
numbers / rulings / narrative (those live in STATE / DECISIONS / specs).

This check makes the signpost honest. It is deliberately MVP: five checks,
each demonstrated by mutation to fail on bad input.

1. well_formed — schema_version known; required keys present; status in the
   fixed enum; predecessor/next_station are string-or-null; current_station
   differs from both; every station name matches a permissive sanity pattern
   (NOT a single canonical format — station names are historically
   heterogeneous: M3c / M6B-OVERMERGE-OBSERVATION-1 / WALL-1b-2c); each
   non_current_names reason is enumerated; current_station is not itself a
   non-current (e.g. umbrella) name.
2. current_station_present — current_station is a non-empty string.
3. spec_paths_safe_and_required — authoritative_spec/expected_spec (when
   present) are repo-internal specs/*.md (no absolute path, no '..');
   expected_spec only needs its parent dir to exist (the file is a
   to-be-created target); authoritative_spec must be non-null AND exist once
   status is past design (in_progress / verification_pending / completed) —
   no working without a landed work order.
4. entry_check_module_resolves — entry_check_module matches weilan.lab.*_check
   and is locatable via importlib.util.find_spec. NOTE: find_spec LOCATES, it
   does not import/execute the target's top-level code — so a one-shot station
   gate (e.g. the preflight check, which reads gitignored memory_store
   artifacts on execution) resolves here without being run and without being
   forced into run_all. The *_check format guard stops a locatable stdlib
   module (e.g. os) from passing.
5. state_anchor_matches — STATE.md's `<!-- project_control:station=X -->`
   anchor equals current_station (machine cross-pin, not prose scraping).

Run:

    python -m weilan.lab.project_control_check
"""

import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Callable, List

ROOT = Path(__file__).resolve().parents[2]
CONTROL_FILE = ROOT / "PROJECT_CONTROL.json"
STATE_FILE = ROOT / "STATE.md"

SCHEMA_VERSION = "weilan_project_control_v1"
REQUIRED_KEYS = {
    "schema_version",
    "current_station",
    "status",
    "authoritative_spec",
    "expected_spec",
    "predecessor",
    "next_station",
    "entry_check_module",
    "non_current_names",
}
STATUS_ENUM = {
    "ready_for_design",
    "in_progress",
    "verification_pending",
    "completed",
    "blocked",
}
# Past design ⇒ a landed authoritative spec is mandatory (no work without order).
SPEC_REQUIRED_STATUSES = {"in_progress", "verification_pending", "completed"}
NON_CURRENT_REASONS = {"umbrella_only", "superseded", "alias_only", "legacy_name"}

# Permissive sanity pattern, NOT canonical: rejects empty / spaces / path
# chars / dots while accepting the repo's heterogeneous real names.
NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]*$")
ENTRY_MODULE_PATTERN = re.compile(r"^weilan\.lab\.\w+_check$")
STATE_ANCHOR_PATTERN = re.compile(
    r"<!--\s*project_control:station=([A-Za-z0-9-]+)\s*-->"
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def parse_control(text: str) -> dict:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise CheckFailure(f"PROJECT_CONTROL.json is not valid JSON: {error}")
    if not isinstance(data, dict):
        raise CheckFailure("PROJECT_CONTROL.json is not a JSON object")
    return data


def check_well_formed(data: dict) -> int:
    if data.get("schema_version") != SCHEMA_VERSION:
        raise CheckFailure(f"schema_version is not {SCHEMA_VERSION!r}")
    missing = sorted(REQUIRED_KEYS - set(data))
    if missing:
        raise CheckFailure(f"missing keys: {missing}")

    status = data["status"]
    if not isinstance(status, str):
        raise CheckFailure("status must be a string")
    if status not in STATUS_ENUM:
        raise CheckFailure(f"status {status!r} not in {sorted(STATUS_ENUM)}")

    current = data["current_station"]
    if current is not None and not isinstance(current, str):
        raise CheckFailure("current_station must be a string or null")
    if isinstance(current, str) and current and not NAME_PATTERN.match(current):
        raise CheckFailure(f"current_station {current!r} is not a well-formed name")

    for field in ("predecessor", "next_station"):
        value = data[field]
        if value is not None and not isinstance(value, str):
            raise CheckFailure(f"{field} must be a string or null")
        if isinstance(value, str) and not NAME_PATTERN.match(value):
            raise CheckFailure(f"{field} {value!r} is not a well-formed name")
        if value is not None and value == current:
            raise CheckFailure(f"current_station must differ from {field}")

    if not isinstance(data["entry_check_module"], str):
        raise CheckFailure("entry_check_module must be a string")
    if data["authoritative_spec"] is not None and not isinstance(
        data["authoritative_spec"], str
    ):
        raise CheckFailure("authoritative_spec must be a string or null")
    if not isinstance(data["expected_spec"], str):
        raise CheckFailure("expected_spec must be a string")

    names = data["non_current_names"]
    if not isinstance(names, list):
        raise CheckFailure("non_current_names must be a list")
    constrained = set()
    for item in names:
        if not isinstance(item, dict) or set(item) != {"name", "reason"}:
            raise CheckFailure(f"non_current_names item malformed: {item!r}")
        name, reason = item["name"], item["reason"]
        if not isinstance(name, str) or not NAME_PATTERN.match(name):
            raise CheckFailure(f"non_current_names name not well-formed: {name!r}")
        if not isinstance(reason, str):
            raise CheckFailure("non_current_names reason must be a string")
        if reason not in NON_CURRENT_REASONS:
            raise CheckFailure(
                f"non_current_names reason {reason!r} not in {sorted(NON_CURRENT_REASONS)}"
            )
        constrained.add(name)
    if current in constrained:
        raise CheckFailure(
            f"current_station {current!r} is a non-current name (umbrella/superseded);"
            " it must not be the current station"
        )
    return len(data)


def check_current_station_present(data: dict) -> None:
    current = data.get("current_station")
    if not isinstance(current, str) or not current.strip():
        raise CheckFailure("current_station is missing or empty")


def _validate_spec_path(value: str, field: str) -> None:
    if value.startswith("/") or "\\" in value or ":" in value:
        raise CheckFailure(f"{field} {value!r} must not be an absolute path")
    if ".." in value.split("/"):
        raise CheckFailure(f"{field} {value!r} must not contain '..'")
    if not (value.startswith("specs/") and value.endswith(".md")):
        raise CheckFailure(f"{field} {value!r} must be a repo-internal specs/*.md path")


def check_spec_paths(data: dict, root: Path = ROOT) -> None:
    expected = data["expected_spec"]
    _validate_spec_path(expected, "expected_spec")
    parent = root / Path(expected).parent
    if not parent.exists():
        raise CheckFailure(f"expected_spec parent dir missing: {parent}")

    auth = data["authoritative_spec"]
    status = data["status"]
    if status in SPEC_REQUIRED_STATUSES:
        if not auth:
            raise CheckFailure(
                f"status {status!r} requires a non-null authoritative_spec"
                " (no work without a landed order)"
            )
        _validate_spec_path(auth, "authoritative_spec")
        if not (root / auth).exists():
            raise CheckFailure(f"authoritative_spec missing: {auth}")
    elif auth is not None:
        _validate_spec_path(auth, "authoritative_spec")
        if not (root / auth).exists():
            raise CheckFailure(f"authoritative_spec set but missing: {auth}")


def check_entry_check_module(data: dict) -> None:
    module = data["entry_check_module"]
    if not isinstance(module, str) or not ENTRY_MODULE_PATTERN.match(module):
        raise CheckFailure(
            f"entry_check_module {module!r} must match weilan.lab.*_check"
        )
    # find_spec LOCATES without executing the target's top-level code.
    try:
        spec = importlib.util.find_spec(module)
    except (ImportError, ValueError, AttributeError) as error:
        raise CheckFailure(f"entry_check_module {module!r} cannot be located: {error!r}")
    if spec is None:
        raise CheckFailure(f"entry_check_module {module!r} not found")


def check_state_anchor(data: dict, state_text: str) -> None:
    matches = STATE_ANCHOR_PATTERN.findall(state_text)
    if not matches:
        raise CheckFailure("STATE.md carries no project_control station anchor")
    if len(matches) != 1:
        raise CheckFailure(
            f"STATE.md must carry exactly one project_control station anchor;"
            f" found {len(matches)}"
        )
    anchored = matches[0]
    current = data["current_station"]
    if anchored != current:
        raise CheckFailure(
            f"STATE.md anchor station {anchored!r} != control current_station {current!r}"
        )


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def _valid_sample() -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "current_station": "M6B-OVERMERGE-OBSERVATION-1",
        "status": "ready_for_design",
        "authoritative_spec": None,
        "expected_spec": "specs/M6B_overmerge_observation_1_design.md",
        "predecessor": "M6B-OVERMERGE-PREFLIGHT-0",
        "next_station": "M6B-OVERMERGE-COUNTERFACTUAL-1",
        "entry_check_module": "weilan.lab.m6b_overmerge_preflight_0_check",
        "non_current_names": [
            {"name": "M6B-OVERMERGE-FALSIFICATION-1", "reason": "umbrella_only"}
        ],
    }


def _expect_failure(action: Callable[[], object], message: str) -> None:
    try:
        action()
    except CheckFailure:
        return
    raise CheckFailure(message)


def selftest_bad_json_detected() -> None:
    _expect_failure(
        lambda: parse_control("{not valid json"),
        "parse accepted invalid JSON",
    )


def selftest_bad_status_detected() -> None:
    sample = _valid_sample()
    sample["status"] = "almost_done"
    _expect_failure(
        lambda: check_well_formed(sample),
        "well_formed accepted a status outside the enum",
    )


def selftest_non_string_status_detected() -> None:
    sample = _valid_sample()
    sample["status"] = []
    _expect_failure(
        lambda: check_well_formed(sample),
        "well_formed crashed on or accepted a non-string status",
    )


def selftest_non_string_current_detected() -> None:
    sample = _valid_sample()
    sample["current_station"] = []
    _expect_failure(
        lambda: check_well_formed(sample),
        "well_formed crashed on or accepted a non-string current_station",
    )


def selftest_self_referential_route_detected() -> None:
    sample = _valid_sample()
    sample["predecessor"] = sample["current_station"]
    _expect_failure(
        lambda: check_well_formed(sample),
        "well_formed accepted current_station == predecessor",
    )


def selftest_umbrella_as_current_detected() -> None:
    sample = _valid_sample()
    sample["current_station"] = "M6B-OVERMERGE-FALSIFICATION-1"
    _expect_failure(
        lambda: check_well_formed(sample),
        "well_formed accepted an umbrella name as current_station",
    )


def selftest_bad_reason_detected() -> None:
    sample = _valid_sample()
    sample["non_current_names"][0]["reason"] = "because"
    _expect_failure(
        lambda: check_well_formed(sample),
        "well_formed accepted a non-enumerated reason",
    )


def selftest_non_string_reason_detected() -> None:
    sample = _valid_sample()
    sample["non_current_names"][0]["reason"] = []
    _expect_failure(
        lambda: check_well_formed(sample),
        "well_formed crashed on or accepted a non-string reason",
    )


def selftest_malformed_name_detected() -> None:
    sample = _valid_sample()
    sample["next_station"] = "has space"
    _expect_failure(
        lambda: check_well_formed(sample),
        "well_formed accepted a malformed station name",
    )


def selftest_missing_current_detected() -> None:
    sample = _valid_sample()
    sample["current_station"] = ""
    _expect_failure(
        lambda: check_current_station_present(sample),
        "presence check accepted an empty current_station",
    )


def selftest_work_without_order_detected() -> None:
    sample = _valid_sample()
    sample["status"] = "in_progress"
    sample["authoritative_spec"] = None
    _expect_failure(
        lambda: check_spec_paths(sample),
        "spec check accepted in_progress without an authoritative spec",
    )


def selftest_absolute_spec_path_detected() -> None:
    sample = _valid_sample()
    sample["expected_spec"] = "/etc/passwd.md"
    _expect_failure(
        lambda: check_spec_paths(sample),
        "spec check accepted an absolute path",
    )


def selftest_dotdot_spec_path_detected() -> None:
    sample = _valid_sample()
    sample["expected_spec"] = "specs/../secrets.md"
    _expect_failure(
        lambda: check_spec_paths(sample),
        "spec check accepted a '..' path",
    )


def selftest_bad_entry_format_detected() -> None:
    sample = _valid_sample()
    sample["entry_check_module"] = "os"
    _expect_failure(
        lambda: check_entry_check_module(sample),
        "entry check accepted a non weilan.lab.*_check module",
    )


def selftest_missing_entry_detected() -> None:
    sample = _valid_sample()
    sample["entry_check_module"] = "weilan.lab.does_not_exist_check"
    _expect_failure(
        lambda: check_entry_check_module(sample),
        "entry check accepted an unresolvable module",
    )


def selftest_anchor_mismatch_detected() -> None:
    sample = _valid_sample()
    _expect_failure(
        lambda: check_state_anchor(sample, "<!-- project_control:station=OTHER-1 -->"),
        "anchor check accepted a mismatched station",
    )


def selftest_anchor_missing_detected() -> None:
    sample = _valid_sample()
    _expect_failure(
        lambda: check_state_anchor(sample, "STATE without any anchor"),
        "anchor check accepted a missing anchor",
    )


def selftest_duplicate_anchor_detected() -> None:
    sample = _valid_sample()
    anchor = "<!-- project_control:station=M6B-OVERMERGE-OBSERVATION-1 -->"
    _expect_failure(
        lambda: check_state_anchor(sample, f"{anchor}\n{anchor}"),
        "anchor check accepted duplicate station anchors",
    )


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== project control check ==")
    failures: List[str] = []

    def run_check(name: str, action: Callable[[], object]) -> None:
        try:
            result = action()
            detail = f" ({result})" if isinstance(result, int) else ""
            print(f"[check] {name}: PASS{detail}")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    if not CONTROL_FILE.exists():
        print(f"[check] control_file_exists: FAIL — {CONTROL_FILE} missing")
        print("RESULT: FAIL (1 problems)")
        return 1

    state_text = STATE_FILE.read_text(encoding="utf-8")
    try:
        data = parse_control(CONTROL_FILE.read_text(encoding="utf-8"))
    except CheckFailure as failure:
        print(f"[check] well_formed: FAIL — {failure}")
        print("RESULT: FAIL (1 problems)")
        return 1

    run_check("well_formed", lambda: check_well_formed(data))
    run_check("current_station_present", lambda: check_current_station_present(data))
    run_check("spec_paths_safe_and_required", lambda: check_spec_paths(data))
    run_check("entry_check_module_resolves", lambda: check_entry_check_module(data))
    run_check("state_anchor_matches", lambda: check_state_anchor(data, state_text))

    selftests = (
        ("bad_json_detected", selftest_bad_json_detected),
        ("bad_status_detected", selftest_bad_status_detected),
        ("non_string_status_detected", selftest_non_string_status_detected),
        ("non_string_current_detected", selftest_non_string_current_detected),
        ("self_referential_route_detected", selftest_self_referential_route_detected),
        ("umbrella_as_current_detected", selftest_umbrella_as_current_detected),
        ("bad_reason_detected", selftest_bad_reason_detected),
        ("non_string_reason_detected", selftest_non_string_reason_detected),
        ("malformed_name_detected", selftest_malformed_name_detected),
        ("missing_current_detected", selftest_missing_current_detected),
        ("work_without_order_detected", selftest_work_without_order_detected),
        ("absolute_spec_path_detected", selftest_absolute_spec_path_detected),
        ("dotdot_spec_path_detected", selftest_dotdot_spec_path_detected),
        ("bad_entry_format_detected", selftest_bad_entry_format_detected),
        ("missing_entry_detected", selftest_missing_entry_detected),
        ("anchor_mismatch_detected", selftest_anchor_mismatch_detected),
        ("anchor_missing_detected", selftest_anchor_missing_detected),
        ("duplicate_anchor_detected", selftest_duplicate_anchor_detected),
    )
    for name, selftest in selftests:
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS — signpost points at reality and lies would be caught")
    return 0


if __name__ == "__main__":
    sys.exit(main())
