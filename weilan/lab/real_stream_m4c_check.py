"""M4c verifier: the real-corpus stream — open vocabulary hits the senses.

1,000 pre-segmented Leipzig news sentences (deterministic slice, committed
with attribution) stream through the scheduler with recall on; then the 42
controlled exam sentences continue as frames 1000..1041 in the SAME life.
That cold-pass state is copied as M5c's read-only noise snapshot. M4c then
streams the 42 exam sentences once more as a raw replay to set verdict-1's
floor.

What is verified, and how each check can fail:

1. stream_completes_intact — the full replayed life finishes and all three
   stores reload under checksum with a closed lineage (strength recomputable)
   and a working recurrence gate; the 1042-frame cold snapshot for M5c is
   also present (self-test: a tampered store copy is refused).
2. replay_floor — verdict-1 wording (user ruling, recorded in the M4
   spec): the exam frames stream twice. The FIRST pass is the
   prefix-honest cold pass — an observation, not a failure mode: the
   exam items' own predicative evidence hasn't arrived yet, so the
   profile-dependent bare-attributive items can honestly miss (measured
   28/36; the two losses are profile-dependent, NOT real-corpus
   corruption — recall on/off both score 28). The official line sits on
   the raw exam REPLAY: >= 30/36 once the exam's own evidence has been
   lived. All three numbers (batch / cold pass / replay) go on record.
   Self-test: 29 on replay is rejected.
3. abstention_observed — M6 baseline numbers, no pass line. The zero
   slot-abstention on real text is a genuine FINDING (the declared
   expectation of high abstention was wrong: the innate rule layer
   parses syntax confidently over unknown content words). Recorded, not
   washed; the OOV-discount decision is deferred by ruling until noise
   deposits demonstrably mislead recall/QA (M5/M6). Self-test: an empty
   measurement is rejected.

Run:

    python -m weilan.lab.real_stream_m4c_check
"""

import json
import shutil
import sys
import time
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from weilan.lab.eval_20_8d import evaluate_item, load_items, winners_of
from weilan.language_ingress.embedding_provider import default_provider
from weilan.language_ingress.marker_lexicon import is_marker
from weilan.memory.deposition import recall_eligible
from weilan.memory.store import (
    DEFAULT_STORE_PATH,
    StoreIntegrityError,
    load_store,
    load_stream_state,
    load_type_store,
)
from weilan.runtime.scheduler import (
    SEMANTIC_STORE_NAME,
    STREAM_STATE_NAME,
    TYPE_STORE_NAME,
    FrameStreamScheduler,
)

SLICE_PATH = Path("corpus") / "leipzig_slice_1k_m4c" / "corpus.json"
# The final replayed life is persisted here for M4c's own audit.
WORK_DIR = DEFAULT_STORE_PATH.parent / "m4c_real_snapshot"
# M5c reads this stricter cold-pass snapshot: 1000 news + first 42 exam
# frames, before the exam replay strengthens controlled facts.
COLD_SNAPSHOT_DIR = DEFAULT_STORE_PATH.parent / "m4c_real_cold_snapshot"
EXPOSURE_FLOOR = 30
RECLUSTER_TRIPWIRE_SECONDS = 120.0


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def slice_texts() -> Tuple[str, ...]:
    payload = json.loads(SLICE_PATH.read_text(encoding="utf-8"))
    return tuple(row["text"] for row in payload["items"])


def run_life(provider) -> Tuple[Path, Dict, List]:
    shutil.rmtree(WORK_DIR, ignore_errors=True)
    shutil.rmtree(COLD_SNAPSHOT_DIR, ignore_errors=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    scheduler = FrameStreamScheduler(WORK_DIR, provider=provider)

    stats = {
        "tokens": 0, "tokens_in_lexicon": 0, "marker_tokens": 0,
        "slots": 0, "abstained_slots": 0, "zero_slot_sentences": 0,
        "supports_fired": 0, "frames": 0,
    }
    recluster_seconds: List[float] = []
    started = time.time()
    from weilan.language_ingress.tokenizer import tokenize

    for text in slice_texts():
        frame_start = time.time()
        result = scheduler.step(text)
        elapsed = time.time() - frame_start
        if result.reclustered:
            recluster_seconds.append(round(elapsed, 1))
        stats["frames"] += 1
        tokens = tokenize(text)
        stats["tokens"] += len(tokens)
        stats["tokens_in_lexicon"] += sum(1 for t in tokens if t.in_lexicon)
        stats["marker_tokens"] += sum(1 for t in tokens if is_marker(t.text))
        if not result.slot_results:
            stats["zero_slot_sentences"] += 1
        for slot in result.slot_results:
            stats["slots"] += 1
            if slot.deferred or slot.final_winner_role == "unknown_or_defer":
                stats["abstained_slots"] += 1
        stats["supports_fired"] += len(result.recall_supports)
    stats["real_seconds"] = round(time.time() - started, 1)

    exam_items = load_items()
    cold_frames = []
    for item in exam_items:
        result = scheduler.step(item.text)
        cold_frames.append((item, result))
    scheduler.flush()
    persist_cold_snapshot()
    replay_frames = []
    for item in exam_items:
        result = scheduler.step(item.text)
        replay_frames.append((item, result))
    scheduler.finalize()
    return WORK_DIR, stats, [recluster_seconds, cold_frames, replay_frames]


def persist_cold_snapshot() -> None:
    COLD_SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    for name in (SEMANTIC_STORE_NAME, STREAM_STATE_NAME):
        shutil.copy2(WORK_DIR / name, COLD_SNAPSHOT_DIR / name)


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_stream_intact(directory: Path) -> Tuple[int, int, int]:
    records = load_store(directory / SEMANTIC_STORE_NAME)
    for record in records.values():
        recomputed = round(sum(e.margin for e in record.lineage), 6)
        if abs(recomputed - record.strength) > 1e-6:
            raise CheckFailure(
                f"lineage does not recompute strength: {record.record_id}"
            )
    eligible = sum(1 for r in records.values() if recall_eligible(r))
    type_records, _, _ = load_type_store(directory / TYPE_STORE_NAME)
    cursor, texts, _, _ = load_stream_state(directory / STREAM_STATE_NAME)
    if cursor != len(texts):
        raise CheckFailure(f"cursor {cursor} != stored texts {len(texts)}")
    surfaces = len({r.surface for r in type_records})
    check_cold_snapshot()
    return len(records), eligible, surfaces


def check_cold_snapshot() -> None:
    records = load_store(COLD_SNAPSHOT_DIR / SEMANTIC_STORE_NAME)
    cursor, texts, _, _ = load_stream_state(COLD_SNAPSHOT_DIR / STREAM_STATE_NAME)
    expected = len(slice_texts()) + len(load_items())
    if cursor != expected or len(texts) != expected:
        raise CheckFailure(
            f"M5c cold snapshot is {cursor}/{len(texts)} frames,"
            f" expected {expected}"
        )
    if not records:
        raise CheckFailure("M5c cold snapshot has no records")


def score_frames(exam_frames) -> Tuple[int, int]:
    correct = 0
    scoreable = 0
    for item, result in exam_frames:
        verdict = evaluate_item(item, winners_of(result.slot_results))
        if verdict.scoreable:
            scoreable += 1
            if verdict.correct:
                correct += 1
    return correct, scoreable


def enforce_replay_floor(correct: int) -> None:
    if correct < EXPOSURE_FLOOR:
        raise CheckFailure(
            f"raw exam replay scored {correct}/36 — below floor"
            f" {EXPOSURE_FLOOR}/36 even after the exam's own evidence"
            f" was lived: accumulated reality corrupted judgment"
        )


def check_observation(stats: Dict) -> None:
    if stats["frames"] == 0 or stats["tokens"] == 0:
        raise CheckFailure("observation saw no frames/tokens; vacuous")


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_floor_can_fail() -> None:
    try:
        enforce_replay_floor(EXPOSURE_FLOOR - 1)
    except CheckFailure:
        return
    raise CheckFailure(f"replay floor accepted {EXPOSURE_FLOOR - 1}/36")


def selftest_tamper_detected(directory: Path) -> None:
    tampered = WORK_DIR.parent / "selftest_m4c_tampered"
    shutil.rmtree(tampered, ignore_errors=True)
    shutil.copytree(directory, tampered)
    path = tampered / SEMANTIC_STORE_NAME
    document = json.loads(path.read_text(encoding="utf-8"))
    document["records"][0]["strength"] = 999.0
    path.write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    try:
        load_store(path)
    except StoreIntegrityError:
        shutil.rmtree(tampered, ignore_errors=True)
        return
    raise CheckFailure("tampered real-stream store was loaded")


def selftest_empty_measurement_rejected() -> None:
    try:
        check_observation({"frames": 0, "tokens": 0})
    except CheckFailure:
        return
    raise CheckFailure("observation accepted an empty measurement")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== M4c real-corpus stream check ==")
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real model unavailable)")
        return 1

    directory, stats, (recluster_seconds, cold_frames, replay_frames) = run_life(
        provider
    )

    failures: List[str] = []
    summary: Dict = {}

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    def intact() -> None:
        records, eligible, surfaces = check_stream_intact(directory)
        summary.update(records=records, eligible=eligible, surfaces=surfaces)

    run_check("stream_completes_intact", intact)

    def floor() -> None:
        from weilan.lab.eval_20_8d import run_resubstitution

        batch = run_resubstitution(load_items())
        cold_correct, _ = score_frames(cold_frames)
        replay_correct, scoreable = score_frames(replay_frames)
        summary.update(
            batch=f"{batch.overall_correct}/{batch.overall_scoreable}",
            cold=f"{cold_correct}/{scoreable}",
            replay=f"{replay_correct}/{scoreable}",
        )
        enforce_replay_floor(replay_correct)

    run_check("replay_floor", floor)
    if "replay" in summary:
        print(
            f"  [verdict-1 record] batch(omniscient)={summary['batch']}"
            f" | prefix-honest cold pass={summary['cold']}"
            f" | raw exam replay={summary['replay']} <- line"
        )
    run_check("abstention_observed", lambda: check_observation(stats))

    coverage = stats["tokens_in_lexicon"] / stats["tokens"]
    marker_rate = stats["marker_tokens"] / stats["tokens"]
    abstain = (
        stats["abstained_slots"] / stats["slots"] if stats["slots"] else 1.0
    )
    zero_slot = stats["zero_slot_sentences"] / stats["frames"]
    throughput = stats["frames"] / stats["real_seconds"]
    tripped = [s for s in recluster_seconds if s > RECLUSTER_TRIPWIRE_SECONDS]
    print(
        f"  [observe M6-baseline] frames={stats['frames']}"
        f" coverage={coverage:.3f} markers={marker_rate:.3f}"
        f" slot_abstain={abstain:.3f} zero_slot={zero_slot:.3f}"
    )
    print(
        f"  [observe] deposits={summary.get('records')}"
        f" gate_passed={summary.get('eligible')}"
        f" type_surfaces={summary.get('surfaces')}"
        f" (zero slot-abstention on real text is a FINDING — OOV-discount"
        f" deferred by ruling until it misleads recall/QA)"
    )
    print(
        f"  [observe] throughput={throughput:.1f} f/s;"
        f" reclusters(s)={recluster_seconds};"
        f" tripwire(>{RECLUSTER_TRIPWIRE_SECONDS:.0f}s)="
        f"{'TRIPPED ' + str(tripped) if tripped else 'clear'}"
    )

    print()
    selftests = (
        ("floor_can_fail", selftest_floor_can_fail),
        ("tamper_detected", lambda: selftest_tamper_detected(directory)),
        ("empty_measurement_rejected", selftest_empty_measurement_rejected),
    )
    for name, selftest in selftests:
        try:
            selftest()
            print(f"[self-test] {name}: PASS (bad input rejected)")
        except CheckFailure as failure:
            failures.append(f"self-test {name}: {failure}")
            print(f"[self-test] {name}: FAIL — {failure}")

    print()
    if failures:
        print(f"RESULT: FAIL ({len(failures)} problems)")
        return 1
    print(f"[snapshot] M5c cold-pass store persisted at {COLD_SNAPSHOT_DIR}")
    print(f"[snapshot] M4c replay store persisted at {WORK_DIR}")
    print(
        "RESULT: PASS — reality streamed, stores intact, judgment"
        " uncorrupted, the M6 baseline is on record"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
