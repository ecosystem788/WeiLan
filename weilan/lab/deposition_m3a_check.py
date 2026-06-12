"""M3a verifier: deposition records and the persistent store.

What is verified, and how each check can fail:

1. lineage_closure — every record has at least one lineage entry; strength
   equals the sum of lineage margins; every lineage entry points at a real
   sentence/slot of the run. A record that cannot account for its own
   strength fails here.
2. store_roundtrip — save then load reproduces the records exactly.
3. label_isolation_of_store — the serialized store contains none of the
   corpus annotation field names. Memory must never absorb the answer key.
4. persistence_across_process — a fresh Python process loads the store and
   reports the same strength/win_count for a probe record, without re-running
   any competition. This is the operational meaning of "重启后知识仍在".
5. accumulation — depositing the same run twice doubles strength and
   win_count: accumulation is real arithmetic, not a flag.

The built-in end-to-end mutation: a stored file with one edited strength
must be rejected by checksum on load (tamper_detected self-test).

Run:

    python -m weilan.lab.deposition_m3a_check
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, List

from weilan.lab.eval_20_8d import load_items
from weilan.memory.deposition import DepositionRecord, deposit_winners
from weilan.memory.store import (
    DEFAULT_STORE_PATH,
    StoreIntegrityError,
    load_store,
    save_store,
)
from weilan.semantic_competition.slot_competition import run_corpus_competitions

TEST_STORE_PATH = DEFAULT_STORE_PATH.parent / "selftest_store.json"
PROBE_KEY = ("agent_of", "狗", "咬", False)
FORBIDDEN_IN_STORE = (
    "validation_group",
    "semantic_family",
    "contrast_key",
    "expected_role",
    "type_anchor",
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def build_records():
    items = load_items()
    texts = tuple(item.text for item in items)
    run = run_corpus_competitions(texts)
    all_results = tuple(r for s in run.sentences for r in s.slot_results)
    records = deposit_winners({}, all_results)
    return run, all_results, records


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_lineage_closure(run, records: Dict) -> None:
    if not records:
        raise CheckFailure("no records deposited; nothing to verify")
    valid_refs = {
        (r.sentence_ref, r.slot_key)
        for s in run.sentences
        for r in s.slot_results
    }
    for key, record in records.items():
        if not record.lineage:
            raise CheckFailure(f"record {key} has no lineage")
        total = round(sum(entry.margin for entry in record.lineage), 6)
        if abs(total - record.strength) > 1e-6:
            raise CheckFailure(
                f"record {key} strength {record.strength} != lineage sum {total}"
            )
        if record.win_count != len(record.lineage):
            raise CheckFailure(f"record {key} win_count != lineage length")
        for entry in record.lineage:
            if (entry.sentence_ref, entry.slot_key) not in valid_refs:
                raise CheckFailure(
                    f"record {key} lineage points at unknown"
                    f" {entry.sentence_ref}:{entry.slot_key}"
                )


def check_store_roundtrip(records: Dict) -> None:
    save_store(records, TEST_STORE_PATH)
    loaded = load_store(TEST_STORE_PATH)
    if set(loaded) != set(records):
        raise CheckFailure("roundtrip lost or invented record keys")
    for key, record in records.items():
        other = loaded[key]
        if (
            abs(other.strength - record.strength) > 1e-9
            or other.win_count != record.win_count
            or other.lineage != record.lineage
        ):
            raise CheckFailure(f"roundtrip mutated record {key}")


def check_label_isolation(path: Path = TEST_STORE_PATH) -> None:
    text = path.read_text(encoding="utf-8")
    hits = tuple(name for name in FORBIDDEN_IN_STORE if name in text)
    if hits:
        raise CheckFailure(f"annotation fields leaked into the store: {hits}")


def check_persistence_across_process(records: Dict) -> None:
    expected = records.get(PROBE_KEY)
    if expected is None:
        raise CheckFailure(f"probe record {PROBE_KEY} missing from deposit")
    script = (
        "import sys; sys.stdout.reconfigure(encoding='utf-8');"
        "from pathlib import Path;"
        "from weilan.memory.store import load_store;"
        f"r = load_store(Path({str(TEST_STORE_PATH)!r}));"
        f"rec = r[('agent_of', '\\u72d7', '\\u54ac', False)];"
        "print(rec.strength, rec.win_count)"
    )
    completed = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True, text=True, encoding="utf-8",
    )
    if completed.returncode != 0:
        raise CheckFailure(f"fresh process failed: {completed.stderr.strip()[:200]}")
    strength_text, count_text = completed.stdout.split()
    if (
        abs(float(strength_text) - expected.strength) > 1e-9
        or int(count_text) != expected.win_count
    ):
        raise CheckFailure(
            f"fresh process read {strength_text}/{count_text};"
            f" expected {expected.strength}/{expected.win_count}"
        )


def check_accumulation(all_results, records: Dict) -> None:
    doubled = deposit_winners(records, all_results)
    probe_once = records[PROBE_KEY]
    probe_twice = doubled[PROBE_KEY]
    if (
        probe_twice.win_count != 2 * probe_once.win_count
        or abs(probe_twice.strength - 2 * probe_once.strength) > 1e-6
    ):
        raise CheckFailure(
            f"second deposit did not accumulate:"
            f" {probe_once.strength}/{probe_once.win_count} ->"
            f" {probe_twice.strength}/{probe_twice.win_count}"
        )


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_tamper_detected(records: Dict) -> None:
    tamper_path = TEST_STORE_PATH.parent / "selftest_tampered.json"
    save_store(records, tamper_path)
    document = json.loads(tamper_path.read_text(encoding="utf-8"))
    document["records"][0]["strength"] = 999.0
    tamper_path.write_text(
        json.dumps(document, ensure_ascii=False), encoding="utf-8"
    )
    try:
        load_store(tamper_path)
    except StoreIntegrityError:
        tamper_path.unlink()
        return
    raise CheckFailure("tampered store was loaded without complaint")


def selftest_lineage_check_can_fail(run) -> None:
    from weilan.memory.deposition import LineageEntry

    broken = {
        ("agent_of", "x", "y", False): DepositionRecord(
            record_id="rec:agent_of:x:y:pos",
            content_key=("agent_of", "x", "y", False),
            strength=5.0, win_count=1,
            lineage=(LineageEntry("sentence:s00:fake", "agent:y", 1.0),),
        )
    }
    try:
        check_lineage_closure(run, broken)
    except CheckFailure:
        return
    raise CheckFailure("lineage check accepted strength != lineage sum")


def selftest_label_scan_can_fail() -> None:
    planted = TEST_STORE_PATH.parent / "selftest_planted.json"
    planted.write_text('{"expected_role": "smuggled"}', encoding="utf-8")
    try:
        check_label_isolation(planted)
    except CheckFailure:
        planted.unlink()
        return
    raise CheckFailure("label scan accepted a store with annotation fields")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== M3a deposition and persistent store check ==")
    run, all_results, records = build_records()
    print(f"[deposit] records={len(records)} from {len(all_results)} slots")
    probe = records.get(PROBE_KEY)
    if probe:
        print(
            f"[probe] {PROBE_KEY}: strength={probe.strength}"
            f" wins={probe.win_count} lineage={len(probe.lineage)}"
        )
    print()

    failures: List[str] = []

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("lineage_closure", lambda: check_lineage_closure(run, records))
    run_check("store_roundtrip", lambda: check_store_roundtrip(records))
    run_check("label_isolation_of_store", check_label_isolation)
    run_check(
        "persistence_across_process",
        lambda: check_persistence_across_process(records),
    )
    run_check("accumulation", lambda: check_accumulation(all_results, records))

    print()
    selftests = (
        ("tamper_detected", lambda: selftest_tamper_detected(records)),
        ("lineage_check_can_fail", lambda: selftest_lineage_check_can_fail(run)),
        ("label_scan_can_fail", selftest_label_scan_can_fail),
    )
    for name, selftest in selftests:
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    # The check doubles as the rebuild driver: persist the real store.
    if not failures:
        path = save_store(records, DEFAULT_STORE_PATH)
        print(f"\n[store] real store written: {path}")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print("RESULT: PASS — deposition is lineage-closed, persistent, and tamper-evident")
    return 0


if __name__ == "__main__":
    sys.exit(main())
