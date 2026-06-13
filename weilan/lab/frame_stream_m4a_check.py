"""M4a verifier: the frame stream's honesty anchors.

The stream cannot be equal to the batch (prefix honesty forbids future
knowledge — amendment recorded in the M4 spec before implementation), so
the anchors are:

1. replay_determinism — the same stream twice leaves bit-identical
   stores: the life is deterministic, not seeded by ambient state.
2. resume_equivalence — streaming everything in one go equals streaming
   half, killing the process, and cold-resuming from disk in a fresh
   process. Contract as amended by M4d (recorded in the M4 spec):
   persistence is checkpointed every PERSIST_INTERVAL frames, so the
   resume starts from the latest checkpoint and deterministically
   re-lives the missing frames — the final state stays bit-identical
   (self-test: a tampered stream state is refused on resume).
3. no_future_leakage — two streams sharing a prefix but differing in
   suffix have bit-identical stores at the prefix boundary, and every
   lineage/recurrence/type reference points into already-processed
   frames only (self-test: a planted ghost reference is caught).
4. scale_318_divergence — the full 318-sentence stream completes with
   valid stores; its divergence from the batch build is measured and
   reported (observation, no pass line — prefix life is allowed to
   differ; the self-test proves the comparator can see differences by
   feeding it a reordered stream).

Run:

    python -m weilan.lab.frame_stream_m4a_check
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from weilan.lab.eval_20_8d import load_items
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.deposition import deposit_winners
from weilan.memory.store import (
    DEFAULT_STORE_PATH,
    StoreIntegrityError,
    load_type_store,
)
from weilan.runtime.scheduler import (
    SEMANTIC_STORE_NAME,
    STREAM_STATE_NAME,
    TYPE_STORE_NAME,
    FrameStreamScheduler,
)
from weilan.semantic_competition.slot_competition import run_corpus_competitions

LEARNING_CORPUS = Path("corpus") / "learning_276_m3f" / "corpus.json"
WORK_ROOT = DEFAULT_STORE_PATH.parent / "selftest_m4a_streams"
STORE_FILES = (SEMANTIC_STORE_NAME, TYPE_STORE_NAME, STREAM_STATE_NAME)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def exam_texts() -> Tuple[str, ...]:
    return tuple(item.text for item in load_items())


def learning_texts() -> Tuple[str, ...]:
    payload = json.loads(LEARNING_CORPUS.read_text(encoding="utf-8"))
    return tuple(row["text"] for row in payload["items"])


def fresh_dir(name: str) -> Path:
    directory = WORK_ROOT / name
    shutil.rmtree(directory, ignore_errors=True)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def stream_into(name: str, texts, provider, finalize: bool = True) -> Path:
    directory = fresh_dir(name)
    scheduler = FrameStreamScheduler(directory, provider=provider)
    for text in texts:
        scheduler.step(text)
    if finalize:
        scheduler.finalize()
    return directory


def snapshot(directory: Path, name: str) -> Path:
    target = WORK_ROOT / name
    shutil.rmtree(target, ignore_errors=True)
    shutil.copytree(directory, target)
    return target


def store_texts(directory: Path) -> Dict[str, str]:
    contents = {}
    for filename in STORE_FILES:
        path = directory / filename
        contents[filename] = (
            path.read_text(encoding="utf-8") if path.exists() else "<absent>"
        )
    return contents


def dirs_equal(a: Path, b: Path) -> Tuple[bool, str]:
    left, right = store_texts(a), store_texts(b)
    for filename in STORE_FILES:
        if left[filename] != right[filename]:
            return False, filename
    return True, ""


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_replay_determinism(texts, provider) -> None:
    dir_a = stream_into("replay_a", texts, provider)
    dir_b = stream_into("replay_b", texts, provider)
    equal, where = dirs_equal(dir_a, dir_b)
    if not equal:
        raise CheckFailure(f"two identical streams diverged in {where}")


def check_resume_equivalence(texts, provider) -> None:
    one_shot = stream_into("resume_full", texts, provider)
    half = len(texts) // 2
    partial = stream_into("resume_partial", texts[:half], provider, finalize=False)
    script = (
        "import sys; sys.stdout.reconfigure(encoding='utf-8');"
        "import json; from pathlib import Path;"
        "from weilan.runtime.scheduler import FrameStreamScheduler;"
        f"texts = json.loads(Path({str(partial / 'resume_payload.json')!r})"
        ".read_text(encoding='utf-8'));"
        f"s = FrameStreamScheduler(Path({str(partial)!r}));"
        # checkpoint contract: resume from the on-disk cursor and re-live
        # the frames the checkpoint had not yet captured
        "[s.step(t) for t in texts[s.cursor:]]; s.finalize();"
        "print('resumed', s.cursor)"
    )
    (partial / "resume_payload.json").write_text(
        json.dumps(list(texts), ensure_ascii=False), encoding="utf-8"
    )
    completed = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True, text=True, encoding="utf-8",
    )
    if completed.returncode != 0:
        raise CheckFailure(
            f"cold resume failed: {completed.stderr.strip()[:300]}"
        )
    (partial / "resume_payload.json").unlink()
    equal, where = dirs_equal(one_shot, partial)
    if not equal:
        raise CheckFailure(f"one-shot and resumed streams diverged in {where}")


def audit_references(directory: Path, allowed_sentence_ids) -> None:
    """Every stored reference must point into already-processed frames."""

    semantic = json.loads(
        (directory / SEMANTIC_STORE_NAME).read_text(encoding="utf-8")
    )
    for row in semantic["records"]:
        for entry in row["lineage"]:
            sid = entry[0].split(":")[1]
            if sid not in allowed_sentence_ids:
                raise CheckFailure(
                    f"lineage points outside processed frames: {entry[0]}"
                )
    state = json.loads(
        (directory / STREAM_STATE_NAME).read_text(encoding="utf-8")
    )
    for row in state["recurrence"]:
        for ref in row["refs"]:
            sid = ref.split(":")[1]
            if sid not in allowed_sentence_ids:
                raise CheckFailure(
                    f"recurrence points outside processed frames: {ref}"
                )
    type_path = directory / TYPE_STORE_NAME
    if type_path.exists():
        _, _, occurrences = load_type_store(type_path)
        for ref in occurrences:
            sid = ref.split(":")[1]
            if sid not in allowed_sentence_ids:
                raise CheckFailure(
                    f"type occurrence outside processed frames: {ref}"
                )


def check_no_future_leakage(texts, provider) -> None:
    prefix_len = len(texts) // 2
    prefix = texts[:prefix_len]
    suffix_a = learning_texts()[:10]
    suffix_b = learning_texts()[10:20]

    dir_a = fresh_dir("leak_a")
    scheduler_a = FrameStreamScheduler(dir_a, provider=provider)
    for text in prefix:
        scheduler_a.step(text)
    snap_a = snapshot(dir_a, "leak_a_at_prefix")
    for text in suffix_a:
        scheduler_a.step(text)
    scheduler_a.finalize()

    dir_b = fresh_dir("leak_b")
    scheduler_b = FrameStreamScheduler(dir_b, provider=provider)
    for text in prefix:
        scheduler_b.step(text)
    snap_b = snapshot(dir_b, "leak_b_at_prefix")
    for text in suffix_b:
        scheduler_b.step(text)
    scheduler_b.finalize()

    equal, where = dirs_equal(snap_a, snap_b)
    if not equal:
        raise CheckFailure(
            f"prefix snapshot depends on the future: diverged in {where}"
        )
    allowed = {f"s{i:02d}" for i in range(prefix_len)}
    audit_references(snap_a, allowed)
    allowed_full = {f"s{i:02d}" for i in range(prefix_len + 10)}
    audit_references(dir_a, allowed_full)


def check_scale_divergence(provider) -> Tuple[int, int, int]:
    texts = exam_texts() + learning_texts()
    directory = stream_into("scale_318", texts, provider)
    semantic = json.loads(
        (directory / SEMANTIC_STORE_NAME).read_text(encoding="utf-8")
    )
    stream_keys = {tuple(row["content_key"]) for row in semantic["records"]}

    batch_run = run_corpus_competitions(texts)
    batch_results = tuple(
        r for s in batch_run.sentences for r in s.slot_results
    )
    batch_records = deposit_winners({}, batch_results)
    batch_keys = {
        tuple(list(key[:3]) + [bool(key[3])]) for key in batch_records
    }
    only_stream = len(stream_keys - batch_keys)
    only_batch = len(batch_keys - stream_keys)
    shared = len(stream_keys & batch_keys)
    if shared == 0:
        raise CheckFailure("stream and batch share no records; stream broken")
    return only_stream, only_batch, shared


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_comparator_can_fail(texts, provider) -> None:
    reordered = texts[1:] + texts[:1]
    dir_a = stream_into("mut_order_a", texts[:12], provider)
    dir_b = stream_into("mut_order_b", reordered[:12], provider)
    equal, _ = dirs_equal(dir_a, dir_b)
    if equal:
        raise CheckFailure(
            "comparator saw no difference between reordered streams —"
            " either it is blind or the life is order-free"
        )


def selftest_tamper_detected(texts, provider) -> None:
    directory = fresh_dir("mut_tamper")
    scheduler = FrameStreamScheduler(directory, provider=provider)
    for text in texts[:6]:
        scheduler.step(text)
    scheduler.flush()
    state_path = directory / STREAM_STATE_NAME
    document = json.loads(state_path.read_text(encoding="utf-8"))
    document["items"][0]["text"] = "被改写的过去"
    state_path.write_text(
        json.dumps(document, ensure_ascii=False), encoding="utf-8"
    )
    try:
        FrameStreamScheduler(directory, provider=provider)
    except StoreIntegrityError:
        return
    raise CheckFailure("scheduler resumed from a tampered stream state")


def selftest_ghost_reference_detected() -> None:
    directory = WORK_ROOT / "leak_a_at_prefix"
    ghost_dir = snapshot(directory, "mut_ghost")
    state_path = ghost_dir / STREAM_STATE_NAME
    document = json.loads(state_path.read_text(encoding="utf-8"))
    document["recurrence"].append(
        {"key": ["agent_of", "幽灵", "句", False],
         "refs": ["sentence:s99:幽灵句"]}
    )
    state_path.write_text(
        json.dumps(document, ensure_ascii=False), encoding="utf-8"
    )
    allowed = {f"s{i:02d}" for i in range(21)}
    try:
        audit_references(ghost_dir, allowed)
    except CheckFailure:
        return
    raise CheckFailure("reference audit accepted a ghost future frame")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("== M4a frame stream check ==")
    provider = default_provider()
    print(f"provider: {provider.provider_kind}")
    if provider.provider_kind.startswith("hash_fallback"):
        print("RESULT: FAIL (real model unavailable)")
        return 1

    texts = exam_texts()
    print(f"[stream] exam corpus {len(texts)} sentences; work dir {WORK_ROOT}")

    failures: List[str] = []
    divergence: Dict = {}

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    run_check("replay_determinism", lambda: check_replay_determinism(texts, provider))
    run_check("resume_equivalence", lambda: check_resume_equivalence(texts, provider))
    run_check("no_future_leakage", lambda: check_no_future_leakage(texts, provider))

    def scale() -> None:
        only_stream, only_batch, shared = check_scale_divergence(provider)
        divergence.update(
            stream_only=only_stream, batch_only=only_batch, shared=shared
        )

    run_check("scale_318_divergence", scale)
    if divergence:
        print(
            f"  [observe] record keys: shared={divergence['shared']}"
            f" stream-only={divergence['stream_only']}"
            f" batch-only={divergence['batch_only']}"
            f" (prefix life vs batch, no pass line)"
        )

    print()
    selftests = (
        ("comparator_can_fail", lambda: selftest_comparator_can_fail(texts, provider)),
        ("tamper_detected", lambda: selftest_tamper_detected(texts, provider)),
        ("ghost_reference_detected", selftest_ghost_reference_detected),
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
    shutil.rmtree(WORK_ROOT, ignore_errors=True)
    print(
        "RESULT: PASS — the stream replays, resumes and never peeks;"
        " divergence from batch measured and on record"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
