"""20.8a verifier: honest tokenizer and per-token occurrence carriers.

Verification philosophy: a check only counts if it can fail. Every positive
check is paired with a mutation self-test that feeds the same check a known-bad
input and requires it to reject. If any self-test cannot produce a failure,
the whole run fails regardless of the positive results.

Separation of knowledge: this harness reads the corpus file and therefore may
see annotation labels. The pipeline modules under test (lexicon_zh, tokenizer,
sentence_occurrences) must never reference them; that isolation is itself one
of the checks, enforced by scanning their source files.

Run:

    python -m weilan.lab.ingress_20_8a_check
"""

import json
import sys
from pathlib import Path
from typing import List, Tuple

from weilan.language_ingress import lexicon_zh, sentence_occurrences, tokenizer
from weilan.language_ingress.occurrence_carrier import build_language_occurrence_carrier
from weilan.language_ingress.sentence_occurrences import (
    SentenceOccurrenceBundle,
    build_sentence_occurrences,
)
from weilan.language_ingress.tokenizer import Token, tokenize

CORPUS_PATH = Path("corpus") / "controlled_small_semantic_corpus_20_6" / "corpus.json"

PIPELINE_MODULE_FILES = (
    Path(lexicon_zh.__file__),
    Path(tokenizer.__file__),
    Path(sentence_occurrences.__file__),
)

# Annotation field names and file-access markers that must not appear in
# pipeline module source. The harness itself may contain them.
FORBIDDEN_IN_PIPELINE = (
    "validation_group",
    "semantic_family",
    "contrast_key",
    "expected_role",
    "type_anchor",
    "item_id",
    "corpus.json",
    "json.load",
    "read_text",
    "open(",
)


class CheckFailure(Exception):
    """Raised by a check when the verified property does not hold."""


# ---------------------------------------------------------------------------
# Checks. Each raises CheckFailure with a reason; silence means the property
# holds for the given input.
# ---------------------------------------------------------------------------

def check_round_trip(text: str, tokens: Tuple[Token, ...]) -> None:
    joined = "".join(token.text for token in tokens)
    if joined != text:
        raise CheckFailure(f"round trip broken: {joined!r} != {text!r}")
    for token in tokens:
        if text[token.start:token.end] != token.text:
            raise CheckFailure(
                f"offset broken: text[{token.start}:{token.end}]"
                f"={text[token.start:token.end]!r} != {token.text!r}"
            )


def check_coverage(text: str, tokens: Tuple[Token, ...]) -> None:
    oov = tuple(token.text for token in tokens if not token.in_lexicon)
    if oov:
        raise CheckFailure(f"out-of-lexicon tokens in {text!r}: {oov}")


def check_context_provenance(bundle: SentenceOccurrenceBundle) -> None:
    for occurrence in bundle.occurrences:
        features = occurrence.raw_trajectory_signature.raw_context_features
        left_nearest_first: List[str] = []
        right: List[str] = []
        for entry in features.offset_pattern:
            mark, _, token_text = entry.partition(":")
            if mark.startswith("L"):
                left_nearest_first.append(token_text)
            else:
                right.append(token_text)
        left = list(reversed(left_nearest_first))
        rebuilt = "".join(left + [occurrence.surface_form] + right)
        if rebuilt != bundle.text:
            raise CheckFailure(
                f"context of {occurrence.occurrence_id} does not rebuild the"
                f" sentence: {rebuilt!r} != {bundle.text!r}"
            )
        span_ref = occurrence.source_span_refs[0]
        span_part = span_ref.rsplit(":", 1)[-1]
        start_text, _, end_text = span_part.partition("-")
        start, end = int(start_text), int(end_text)
        if bundle.text[start:end] != occurrence.surface_form:
            raise CheckFailure(
                f"span of {occurrence.occurrence_id} does not point at its"
                f" surface form: {bundle.text[start:end]!r}"
                f" != {occurrence.surface_form!r}"
            )


def check_label_isolation_source(source: str, origin: str) -> None:
    hits = tuple(name for name in FORBIDDEN_IN_PIPELINE if name in source)
    if hits:
        raise CheckFailure(f"forbidden names in {origin}: {hits}")


# ---------------------------------------------------------------------------
# Mutation self-tests. Each feeds a check a known-bad input and requires a
# CheckFailure. A silent check here invalidates the whole run.
# ---------------------------------------------------------------------------

def selftest_round_trip_can_fail() -> None:
    bad_tokens = (Token(text="狗", start=0, end=1, in_lexicon=True),)
    try:
        check_round_trip("狗咬人", bad_tokens)
    except CheckFailure:
        return
    raise CheckFailure("round-trip check accepted a truncated token layer")


def selftest_offsets_can_fail() -> None:
    bad_tokens = (
        Token(text="狗", start=0, end=1, in_lexicon=True),
        Token(text="咬人", start=0, end=2, in_lexicon=False),
    )
    try:
        check_round_trip("狗咬人", bad_tokens)
    except CheckFailure:
        return
    raise CheckFailure("offset check accepted tokens with wrong offsets")


def selftest_coverage_can_fail() -> None:
    crippled = frozenset({"果"})
    tokens = tokenize("苹果", words=crippled, max_word_length=1)
    try:
        check_coverage("苹果", tokens)
    except CheckFailure:
        return
    raise CheckFailure("coverage check accepted out-of-lexicon tokens")


def selftest_provenance_can_fail() -> None:
    tampered = build_language_occurrence_carrier(
        occurrence_id="occ:selftest:t01:咬",
        surface_form="咬",
        sentence_ref="sentence:selftest:狗咬人",
        left_context=("人",),
        right_context=("狗",),
        span_ref="span:selftest:1-2",
        provisional_type_ref="provisional_type:surface:咬",
    )
    bundle = SentenceOccurrenceBundle(
        sentence_index=999,
        sentence_ref="sentence:selftest:狗咬人",
        text="狗咬人",
        tokens=tokenize("狗咬人"),
        occurrences=(tampered,),
    )
    try:
        check_context_provenance(bundle)
    except CheckFailure:
        return
    raise CheckFailure("provenance check accepted swapped left/right context")


def selftest_label_scan_can_fail() -> None:
    planted = "score = row['expected_role']"
    try:
        check_label_isolation_source(planted, "selftest:planted")
    except CheckFailure:
        return
    raise CheckFailure("label scan accepted a planted annotation field name")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    payload = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    texts = [row["text"] for row in payload["items"]]

    failures: List[str] = []
    bundles: List[SentenceOccurrenceBundle] = []

    print("== 20.8a honest ingress check ==")
    print()
    print("[segmentations]")
    for index, text in enumerate(texts):
        bundle = build_sentence_occurrences(sentence_index=index, text=text)
        bundles.append(bundle)
        print(f"  s{index:02d} {text} -> {'/'.join(t.text for t in bundle.tokens)}")

    total_tokens = sum(len(bundle.tokens) for bundle in bundles)
    vocabulary = {token.text for bundle in bundles for token in bundle.tokens}
    total_occurrences = sum(len(bundle.occurrences) for bundle in bundles)
    print()
    print(
        f"[stats] sentences={len(bundles)} tokens={total_tokens}"
        f" vocabulary={len(vocabulary)} occurrences={total_occurrences}"
        f" lexicon={len(lexicon_zh.WORDS)} ({lexicon_zh.LEXICON_VERSION})"
    )
    print()

    positive_checks = (
        ("round_trip_and_offsets", lambda b: check_round_trip(b.text, b.tokens)),
        ("lexicon_coverage", lambda b: check_coverage(b.text, b.tokens)),
        ("context_provenance", check_context_provenance),
    )
    for name, check in positive_checks:
        bad = []
        for bundle in bundles:
            try:
                check(bundle)
            except CheckFailure as failure:
                bad.append(str(failure))
        if bad:
            failures.extend(f"{name}: {reason}" for reason in bad)
            print(f"[check] {name}: FAIL ({len(bad)} failures)")
            for reason in bad[:5]:
                print(f"        {reason}")
        else:
            print(f"[check] {name}: PASS ({len(bundles)} sentences)")

    isolation_failures = []
    for module_file in PIPELINE_MODULE_FILES:
        try:
            check_label_isolation_source(
                module_file.read_text(encoding="utf-8"), module_file.name
            )
        except CheckFailure as failure:
            isolation_failures.append(str(failure))
    if isolation_failures:
        failures.extend(isolation_failures)
        print(f"[check] label_isolation: FAIL {isolation_failures}")
    else:
        print(
            f"[check] label_isolation: PASS"
            f" ({len(PIPELINE_MODULE_FILES)} pipeline modules scanned)"
        )

    print()
    selftests = (
        ("round_trip_can_fail", selftest_round_trip_can_fail),
        ("offsets_can_fail", selftest_offsets_can_fail),
        ("coverage_can_fail", selftest_coverage_can_fail),
        ("provenance_can_fail", selftest_provenance_can_fail),
        ("label_scan_can_fail", selftest_label_scan_can_fail),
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
    print("RESULT: PASS — checks hold and every check demonstrated it can fail")
    return 0


if __name__ == "__main__":
    sys.exit(main())
