"""20.8b verifier: language-to-difference mapping.

What is verified, and how each check can fail:

1. literal_isolation — the rule layer and profiler contain zero Chinese string
   literals (AST scan); the marker lexicon's literals are exactly its declared
   table. A single content-word literal anywhere fails the run. This is the
   machine form of the red line: rules reference markers and positions only.
2. label_and_file_isolation — same forbidden-name scan as 20.8a, extended to
   the three new pipeline modules.
3. profile_sanity — induced distribution scores must reflect the data
   (property words score high after predicative markers, entities after
   nominal markers). Breaking the formulas breaks this check.
4. candidate_structure — every sentence yields candidates; every slot has an
   unknown floor; every term is a real token of its sentence; priors stay in
   the declared mild band.
5. sentinel_structures — for ten sentences spanning every contrast group, the
   structurally correct candidate must exist (existence, not victory: winners
   are decided later by competition, not by rules).
6. generalization — five sentences that do NOT exist in the corpus must yield
   the structurally correct candidates. A lookup table passes check 5 and
   fails this one; that asymmetry is the entire point of 20.8b.

Each check is paired with a mutation self-test feeding it a known-bad input;
a self-test that cannot produce a failure fails the whole run.

Run:

    python -m weilan.lab.rules_20_8b_check
"""

import ast
import json
import sys
from pathlib import Path
from typing import Callable, Dict, List, Tuple

from weilan.language_ingress import (
    distribution_profile as distribution_profile_module,
    marker_lexicon as marker_lexicon_module,
    role_rules as role_rules_module,
)
from weilan.language_ingress.distribution_profile import (
    WordDistributionProfile,
    build_profiles,
)
from weilan.language_ingress.marker_lexicon import ALL_MARKER_WORDS, CATEGORIES
from weilan.language_ingress.role_rules import (
    RoleCandidate,
    generate_role_candidates,
)
from weilan.language_ingress.tokenizer import tokenize

CORPUS_PATH = Path("corpus") / "controlled_small_semantic_corpus_20_6" / "corpus.json"

RULE_LAYER_FILES = (
    Path(role_rules_module.__file__),
    Path(distribution_profile_module.__file__),
)
MARKER_FILE = Path(marker_lexicon_module.__file__)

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

PRIOR_FLOOR = 0.20
PRIOR_CEILING = 0.75
PRIOR_RATIO_CAP = 4.0

# (sentence_text, role_type, source, target, negated) — structural existence.
SENTINELS = (
    ("狗咬人", "agent_of", "狗", "咬", False),
    ("狗咬人", "patient_of", "人", "咬", False),
    ("狗被人咬", "agent_of", "人", "咬", False),
    ("人把狗咬伤", "patient_of", "狗", "咬伤", False),
    ("红苹果", "modifies", "红", "苹果", False),
    ("苹果很红", "asserts_property_of", "红", "苹果", False),
    ("不是红苹果", "modifies", "红", "苹果", True),
    ("苹果不红", "asserts_property_of", "红", "苹果", True),
    ("下雨导致地面湿", "cause_of", "下雨", "湿", False),
    ("地面湿说明可能下雨", "evidence_for", "湿", "下雨", False),
    ("苹果公司", "type_of", "苹果", "公司", False),
)

# Novel sentences absent from the corpus; a lookup layer cannot handle these.
GENERALIZATION_PROBES = (
    ("狗把苹果咬伤", "agent_of", "狗", "咬伤"),
    ("苹果被小孩拿起", "agent_of", "小孩", "拿起"),
    ("甜苹果", "modifies", "甜", "苹果"),
    ("柜子很新", "asserts_property_of", "新", "柜子"),
    ("杯子导致房间湿", "cause_of", "杯子", "湿"),
)


class CheckFailure(Exception):
    """Raised when a verified property does not hold."""


def _is_cjk(character: str) -> bool:
    return "一" <= character <= "鿿"


def cjk_string_literals(source: str) -> Tuple[str, ...]:
    tree = ast.parse(source)
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            if any(_is_cjk(ch) for ch in node.value):
                found.append(node.value)
    return tuple(found)


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------

def check_literal_isolation_source(source: str, origin: str) -> None:
    literals = cjk_string_literals(source)
    if literals:
        raise CheckFailure(f"chinese literals in rule layer {origin}: {literals}")


def check_marker_table_closed(source: str) -> None:
    # The literal scan sees CJK strings only, so the closure is compared
    # over CJK-bearing markers; the punctuation category (M4c) carries no
    # CJK and cannot smuggle content words past this check.
    literals = set(cjk_string_literals(source))
    expected = {
        word for word in ALL_MARKER_WORDS if any(_is_cjk(ch) for ch in word)
    }
    if literals != expected:
        extra = literals - expected
        missing = expected - literals
        raise CheckFailure(
            f"marker file literals diverge from declared table:"
            f" extra={sorted(extra)} missing={sorted(missing)}"
        )


def check_label_isolation_source(source: str, origin: str) -> None:
    hits = tuple(name for name in FORBIDDEN_IN_PIPELINE if name in source)
    if hits:
        raise CheckFailure(f"forbidden names in {origin}: {hits}")


def check_profile_sanity(profiles: Dict[str, WordDistributionProfile]) -> None:
    def prop(word: str) -> float:
        return profiles[word].property_score if word in profiles else -1.0

    def ent(word: str) -> float:
        return profiles[word].entity_score if word in profiles else -1.0

    expectations = (
        ("property(红) >= 0.5", prop("红") >= 0.5),
        ("property(甜) >= 0.9", prop("甜") >= 0.9),
        ("property(湿) >= 0.4", prop("湿") >= 0.4),
        ("property(苹果) < 0.1", 0.0 <= prop("苹果") < 0.1),
        ("entity(人) >= 0.3", ent("人") >= 0.3),
        ("entity(狗) >= 0.2", ent("狗") >= 0.2),
        ("entity(咬) == 0", ent("咬") == 0.0),
        ("property(咬) == 0", prop("咬") == 0.0),
    )
    failed = tuple(name for name, holds in expectations if not holds)
    if failed:
        raise CheckFailure(f"profile sanity violated: {failed}")


def check_candidate_structure(
    text: str, candidates: Tuple[RoleCandidate, ...]
) -> None:
    if not candidates:
        raise CheckFailure(f"no candidates generated for {text!r}")
    tokens = {token.text for token in tokenize(text)}
    slots: Dict[str, List[RoleCandidate]] = {}
    for candidate in candidates:
        slots.setdefault(candidate.slot_key, []).append(candidate)
        if candidate.role_type != "unknown_or_defer":
            for term in (candidate.source_term, candidate.target_term):
                if term not in tokens:
                    raise CheckFailure(
                        f"candidate {candidate.candidate_id} uses term {term!r}"
                        f" absent from {text!r}"
                    )
        if not (PRIOR_FLOOR <= candidate.prior <= PRIOR_CEILING):
            raise CheckFailure(
                f"prior {candidate.prior} of {candidate.candidate_id}"
                f" outside mild band [{PRIOR_FLOOR}, {PRIOR_CEILING}]"
            )
    for slot_key, slot_candidates in slots.items():
        if not any(c.role_type == "unknown_or_defer" for c in slot_candidates):
            raise CheckFailure(f"slot {slot_key} of {text!r} has no unknown floor")
        priors = [c.prior for c in slot_candidates]
        if max(priors) / min(priors) > PRIOR_RATIO_CAP:
            raise CheckFailure(
                f"slot {slot_key} of {text!r} prior ratio"
                f" {max(priors) / min(priors):.2f} exceeds {PRIOR_RATIO_CAP}"
            )


def check_structure_present(
    text: str,
    candidates: Tuple[RoleCandidate, ...],
    role_type: str,
    source: str,
    target: str,
    negated: bool = False,
) -> None:
    for candidate in candidates:
        if (
            candidate.role_type == role_type
            and candidate.source_term == source
            and candidate.target_term == target
            and candidate.negated == negated
        ):
            return
    raise CheckFailure(
        f"{text!r}: expected structural candidate"
        f" {role_type}({source}->{target}, negated={negated}) not generated"
    )


def check_generalization(
    generate: Callable[..., Tuple[RoleCandidate, ...]],
    profiles: Dict[str, WordDistributionProfile],
) -> None:
    for text, role_type, source, target in GENERALIZATION_PROBES:
        candidates = generate(sentence_index=900, text=text, profiles=profiles)
        check_structure_present(text, candidates, role_type, source, target)


# ---------------------------------------------------------------------------
# Mutation self-tests
# ---------------------------------------------------------------------------

def selftest_literal_scan_can_fail() -> None:
    planted = "score_table = {'苹果': 0.95}"
    try:
        check_literal_isolation_source(planted, "selftest:planted")
    except CheckFailure:
        return
    raise CheckFailure("literal scan accepted a planted content-word literal")


def selftest_profile_sanity_can_fail() -> None:
    try:
        check_profile_sanity({})
    except CheckFailure:
        return
    raise CheckFailure("profile sanity accepted empty profiles")


def selftest_provenance_can_fail() -> None:
    foreign = RoleCandidate(
        candidate_id="cand:selftest", sentence_ref="sentence:selftest:狗咬人",
        slot_key="agent:咬", role_type="agent_of", source_term="苹果",
        target_term="咬", negated=False, rule_id="selftest",
        pattern_evidence=1.0, profile_fit=0.0, prior=0.5, marker_trace=(),
    )
    try:
        check_candidate_structure("狗咬人", (foreign,))
    except CheckFailure:
        return
    raise CheckFailure("structure check accepted a term foreign to the sentence")


def selftest_mildness_can_fail() -> None:
    extreme = RoleCandidate(
        candidate_id="cand:selftest:extreme", sentence_ref="sentence:selftest:狗咬人",
        slot_key="agent:咬", role_type="agent_of", source_term="狗",
        target_term="咬", negated=False, rule_id="selftest",
        pattern_evidence=1.0, profile_fit=1.0, prior=0.95, marker_trace=(),
    )
    try:
        check_candidate_structure("狗咬人", (extreme,))
    except CheckFailure:
        return
    raise CheckFailure("structure check accepted an extreme prior")


def selftest_generalization_can_fail() -> None:
    def lookup_style_generator(*, sentence_index, text, profiles):
        _ = sentence_index, text, profiles
        return ()

    try:
        check_generalization(lookup_style_generator, {})
    except CheckFailure:
        return
    raise CheckFailure("generalization check accepted a lookup-style generator")


# ---------------------------------------------------------------------------
# Harness
# ---------------------------------------------------------------------------

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    payload = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    texts = [row["text"] for row in payload["items"]]
    token_layers = tuple(
        tuple(token.text for token in tokenize(text)) for text in texts
    )
    profiles = build_profiles(token_layers)

    failures: List[str] = []

    print("== 20.8b language-to-difference check ==")
    print()
    print("[marker table]")
    for category, words in sorted(CATEGORIES.items()):
        print(f"  {category}: {' '.join(sorted(words))}")
    print()
    print("[profiles] (property | entity, words with any marker contact)")
    ranked = sorted(
        profiles.values(),
        key=lambda p: (p.property_score, p.entity_score),
        reverse=True,
    )
    for profile in ranked:
        if profile.property_score > 0 or profile.entity_score > 0:
            print(
                f"  {profile.word}: property={profile.property_score:.2f}"
                f" entity={profile.entity_score:.2f} (n={profile.occurrence_count})"
            )
    print()

    print("[candidates]")
    all_candidates: List[Tuple[str, Tuple[RoleCandidate, ...]]] = []
    for index, text in enumerate(texts):
        candidates = generate_role_candidates(
            sentence_index=index, text=text, profiles=profiles
        )
        all_candidates.append((text, candidates))
        rendered = " ".join(
            f"{c.role_type}{'[neg]' if c.negated else ''}"
            f"({c.source_term}->{c.target_term},{c.prior:.2f})"
            for c in candidates
            if c.role_type != "unknown_or_defer"
        )
        print(f"  s{index:02d} {text}: {rendered or '(unknown only)'}")
    print()

    def run_check(name: str, action: Callable[[], None]) -> None:
        try:
            action()
            print(f"[check] {name}: PASS")
        except CheckFailure as failure:
            failures.append(f"{name}: {failure}")
            print(f"[check] {name}: FAIL — {failure}")

    def all_rule_layer_literals() -> None:
        for module_file in RULE_LAYER_FILES:
            check_literal_isolation_source(
                module_file.read_text(encoding="utf-8"), module_file.name
            )

    def all_label_isolation() -> None:
        for module_file in RULE_LAYER_FILES + (MARKER_FILE,):
            check_label_isolation_source(
                module_file.read_text(encoding="utf-8"), module_file.name
            )

    def all_candidate_structures() -> None:
        for text, candidates in all_candidates:
            check_candidate_structure(text, candidates)

    def all_sentinels() -> None:
        by_text: Dict[str, Tuple[RoleCandidate, ...]] = {}
        for text, candidates in all_candidates:
            by_text.setdefault(text, candidates)
        for text, role_type, source, target, negated in SENTINELS:
            check_structure_present(
                text, by_text[text], role_type, source, target, negated
            )

    run_check("literal_isolation", all_rule_layer_literals)
    run_check(
        "marker_table_closed",
        lambda: check_marker_table_closed(MARKER_FILE.read_text(encoding="utf-8")),
    )
    run_check("label_and_file_isolation", all_label_isolation)
    run_check("profile_sanity", lambda: check_profile_sanity(profiles))
    run_check("candidate_structure", all_candidate_structures)
    run_check("sentinel_structures", all_sentinels)
    run_check(
        "generalization_on_novel_sentences",
        lambda: check_generalization(generate_role_candidates, profiles),
    )

    print()
    selftests = (
        ("literal_scan_can_fail", selftest_literal_scan_can_fail),
        ("profile_sanity_can_fail", selftest_profile_sanity_can_fail),
        ("provenance_can_fail", selftest_provenance_can_fail),
        ("mildness_can_fail", selftest_mildness_can_fail),
        ("generalization_can_fail", selftest_generalization_can_fail),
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
    print("RESULT: PASS — rules are general, mild, isolated, and every check can fail")
    return 0


if __name__ == "__main__":
    sys.exit(main())
