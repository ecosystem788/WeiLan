"""M3e verifier: the recurrence gate on recall admission.

What is verified, and how each check can fail:

1. eligible_set_exact — recall (through the real recall_winner_records
   gate) admits exactly the records whose lineage spans >= 2 distinct
   sentences: nothing weak slips in, nothing strong is dropped. A poisoned
   filter fails (self-test).
2. replay_immunity — re-depositing the same corpus grows strength and
   win_count but changes no record's recall eligibility: a memory must not
   promote itself by replaying its own observations. The self-test shows a
   win_count-based impostor gate WOULD promote weak records on replay —
   the distinct-source choice is load-bearing, not cosmetic.
3. lineage_truncation_demotes — cutting an eligible record's lineage to a
   single sentence revokes admission: the gate responds to evidence
   removal, not to a cached flag.
4. eligibility_from_disk — a fresh process recomputes the same eligible
   set from the store file alone (the gate is derivable from lineage; no
   in-memory state needed). Pointing it at a missing store fails (self-test).
5. strength_grows_on_replay — every re-deposited key strictly gains
   strength and win_count (the M3a accumulation property, re-verified
   beside the gate it now feeds). A no-change claim is rejected (self-test).

The declared M3 regression guard — recall LOO >= 8/10 — is enforced by
recall_m3d_check in the same suite run, not duplicated here.

Run:

    python -m weilan.lab.reinforcement_m3e_check
"""

import subprocess
import sys
from typing import Callable, Dict, List

from weilan.lab.eval_20_8d import load_items
from weilan.memory.deposition import (
    DepositionRecord,
    RECALL_MIN_SOURCES,
    deposit_winners,
    distinct_source_count,
    recall_eligible,
)
from weilan.memory.store import DEFAULT_STORE_PATH, save_store
from weilan.memory.type_clusters import TypeOccurrence
from weilan.memory.working_frame import recall_winner_records
from weilan.semantic_competition.slot_competition import run_corpus_competitions

TEST_STORE = DEFAULT_STORE_PATH.parent / "selftest_reinforcement_store.json"


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def build_records():
    texts = tuple(item.text for item in load_items())
    run = run_corpus_competitions(texts)
    all_results = tuple(r for s in run.sentences for r in s.slot_results)
    return deposit_winners({}, all_results), all_results


def _probe_occurrence(term: str) -> TypeOccurrence:
    return TypeOccurrence(
        occurrence_ref=f"occ:probe:{term}",
        surface=term,
        sentence_index=-1,
        sentence_text=term,
        context_tokens=(),
    )


def eligible_ids(records: Dict) -> List[str]:
    return sorted(
        record.record_id for record in records.values() if recall_eligible(record)
    )


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_eligible_set_exact(records: Dict, gate=recall_winner_records) -> None:
    for key, record in records.items():
        occurrences = (_probe_occurrence(key[1]),)
        recalled = gate(occurrences, records)
        admitted = any(r.record_id == record.record_id for r in recalled)
        should = distinct_source_count(record) >= RECALL_MIN_SOURCES
        if admitted and not should:
            raise CheckFailure(
                f"weak record slipped through the gate: {record.record_id}"
                f" (sources={distinct_source_count(record)})"
            )
        if should and not admitted:
            raise CheckFailure(
                f"eligible record was dropped: {record.record_id}"
            )


def check_replay_immunity(records: Dict, all_results) -> Dict:
    replayed = deposit_winners(records, all_results)
    before = set(eligible_ids(records))
    after = set(eligible_ids(replayed))
    if before != after:
        promoted = after - before
        demoted = before - after
        raise CheckFailure(
            f"replay changed eligibility: promoted={sorted(promoted)[:3]}"
            f" demoted={sorted(demoted)[:3]}"
        )
    for key, record in records.items():
        if distinct_source_count(replayed[key]) != distinct_source_count(record):
            raise CheckFailure(
                f"replay changed source diversity of {record.record_id}"
            )
    return replayed


def check_lineage_truncation_demotes(records: Dict, gate=recall_eligible) -> None:
    eligible = [r for r in records.values() if recall_eligible(r)]
    if not eligible:
        raise CheckFailure("no eligible record exists to truncate")
    record = eligible[0]
    first_source = record.lineage[0].sentence_ref
    truncated = DepositionRecord(
        record_id=record.record_id,
        content_key=record.content_key,
        strength=record.strength,
        win_count=record.win_count,
        lineage=tuple(
            entry for entry in record.lineage
            if entry.sentence_ref == first_source
        ),
    )
    if gate(truncated):
        raise CheckFailure(
            f"single-source lineage kept admission: {record.record_id}"
        )


def check_eligibility_from_disk(records: Dict, store_path=TEST_STORE) -> None:
    """Compare against a store the CALLER saved; saving here would make the
    missing-store drill impossible (the check would resurrect the store)."""

    expected = eligible_ids(records)
    script = (
        "import sys; sys.stdout.reconfigure(encoding='utf-8');"
        "from pathlib import Path;"
        "from weilan.memory.store import load_store;"
        "from weilan.memory.deposition import recall_eligible;"
        f"records = load_store(Path({str(store_path)!r}));"
        "ids = sorted(r.record_id for r in records.values() if recall_eligible(r));"
        "print(len(ids));"
        "print('|'.join(ids))"
    )
    completed = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True, text=True, encoding="utf-8",
    )
    if completed.returncode != 0:
        raise CheckFailure(f"fresh process failed: {completed.stderr.strip()[:300]}")
    lines = completed.stdout.strip().splitlines()
    if len(lines) < 2:
        raise CheckFailure(
            f"fresh process found no eligible records (output: {lines!r})"
        )
    got = lines[-1].split("|") if lines[-1] else []
    if int(lines[-2]) != len(expected) or got != expected:
        raise CheckFailure(
            f"fresh process eligible set differs: {len(got)} vs {len(expected)}"
        )


def check_strength_grows(records: Dict, replayed: Dict) -> None:
    grew = 0
    for key, record in records.items():
        after = replayed[key]
        if after.win_count > record.win_count:
            if after.strength <= record.strength:
                raise CheckFailure(
                    f"win_count grew but strength did not: {record.record_id}"
                )
            grew += 1
    if grew == 0:
        raise CheckFailure("replay re-deposited nothing; growth unverifiable")


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_exactness_can_fail(records: Dict) -> None:
    def poisoned_gate(occurrences, deposition_records):
        terms = {o.surface for o in occurrences}
        return tuple(
            record
            for key, record in deposition_records.items()
            if key[1] in terms or key[2] in terms
        )

    try:
        check_eligible_set_exact(records, gate=poisoned_gate)
    except CheckFailure:
        return
    raise CheckFailure("exactness check accepted an ungated recall")


def selftest_impostor_gate_detected(records: Dict, all_results) -> None:
    replayed = deposit_winners(records, all_results)
    impostor = {
        r.record_id
        for r in replayed.values()
        if r.win_count >= RECALL_MIN_SOURCES
    }
    true_gate = set(eligible_ids(replayed))
    if impostor == true_gate:
        raise CheckFailure(
            "win_count gate equals source gate after replay —"
            " the distinct-source choice is not load-bearing on this corpus"
        )


def selftest_cached_flag_gate_detected(records: Dict) -> None:
    cached = set(eligible_ids(records))

    def cached_flag_gate(record: DepositionRecord) -> bool:
        return record.record_id in cached

    try:
        check_lineage_truncation_demotes(records, gate=cached_flag_gate)
    except CheckFailure:
        return
    raise CheckFailure(
        "truncation check accepted a gate that ignores current lineage"
    )


def selftest_missing_store_detected(records: Dict) -> None:
    ghost = TEST_STORE.parent / "selftest_reinforcement_ghost.json"
    if ghost.exists():
        ghost.unlink()
    try:
        check_eligibility_from_disk(records, store_path=ghost)
    finally:
        if ghost.exists():
            ghost.unlink()


def selftest_growth_check_can_fail(records: Dict) -> None:
    try:
        check_strength_grows(records, records)
    except CheckFailure:
        return
    raise CheckFailure("growth check accepted a no-op replay")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== M3e reinforcement / recurrence gate check ==")
    records, all_results = build_records()
    eligible = eligible_ids(records)
    weak = len(records) - len(eligible)
    print(
        f"[gate] records={len(records)} eligible={len(eligible)} weak={weak}"
        f" (RECALL_MIN_SOURCES={RECALL_MIN_SOURCES})"
    )
    for record_id in eligible[:8]:
        print(f"  eligible: {record_id}")
    print()

    failures: List[str] = []
    replayed_holder: Dict = {}

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    def replay_and_hold() -> None:
        replayed_holder["records"] = check_replay_immunity(records, all_results)

    run_check("eligible_set_exact", lambda: check_eligible_set_exact(records))
    run_check("replay_immunity", replay_and_hold)
    run_check(
        "lineage_truncation_demotes",
        lambda: check_lineage_truncation_demotes(records),
    )
    save_store(records, TEST_STORE)
    run_check("eligibility_from_disk", lambda: check_eligibility_from_disk(records))
    run_check(
        "strength_grows_on_replay",
        lambda: check_strength_grows(
            records, replayed_holder.get("records", records)
        ),
    )

    print()

    def expect_failure(name: str, action: Callable[[], None]) -> None:
        try:
            action()
        except CheckFailure:
            print(f"[self-test] {name}: PASS (bad input rejected)")
            return
        failures.append(f"self-test {name}: bad input was accepted")
        print(f"[self-test] {name}: FAIL — bad input was accepted")

    try:
        selftest_exactness_can_fail(records)
        print("[self-test] exactness_can_fail: PASS (bad input rejected)")
    except CheckFailure as failure:
        failures.append(f"self-test exactness_can_fail: {failure}")
        print(f"[self-test] exactness_can_fail: FAIL — {failure}")

    try:
        selftest_impostor_gate_detected(records, all_results)
        print("[self-test] impostor_gate_detected: PASS (win_count gate diverges)")
    except CheckFailure as failure:
        failures.append(f"self-test impostor_gate_detected: {failure}")
        print(f"[self-test] impostor_gate_detected: FAIL — {failure}")

    try:
        selftest_cached_flag_gate_detected(records)
        print("[self-test] cached_flag_gate_detected: PASS (bad gate rejected)")
    except CheckFailure as failure:
        failures.append(f"self-test cached_flag_gate_detected: {failure}")
        print(f"[self-test] cached_flag_gate_detected: FAIL — {failure}")

    expect_failure(
        "missing_store_detected",
        lambda: selftest_missing_store_detected(records),
    )

    try:
        selftest_growth_check_can_fail(records)
        print("[self-test] growth_check_can_fail: PASS (bad input rejected)")
    except CheckFailure as failure:
        failures.append(f"self-test growth_check_can_fail: {failure}")
        print(f"[self-test] growth_check_can_fail: FAIL — {failure}")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print(
        f"RESULT: PASS — recall admits {len(eligible)}/{len(records)} records;"
        f" replay cannot buy a seat, new sentences can"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
