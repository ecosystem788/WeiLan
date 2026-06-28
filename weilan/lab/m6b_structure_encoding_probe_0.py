"""M6B-STRUCTURE-ENCODING-PROBE-0.

Characterize-only lab runner for a label-free, background-N-dependent sparse
relation encoding.  It does not call the scheduler, online type former, WIR,
kernel, arena, competition, collapse, or stable memory.

The production boundary is deliberately split in two:

* ``ProbeView`` contains only observable text/tokens/target identity.  It has no
  sense field and is the only probe object accepted by encoders/profile code.
* oracle sense labels remain in ``ProbeOracle`` and are used only after all
  similarities have been computed, to construct within/cross audit pairs.

Design: ``specs/M6B_structure_encoding_probe_0_design.md``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import time
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Mapping, MutableMapping, Optional, Sequence, Tuple

from weilan.language_ingress.corpus_adapter import build_staging_manifest
from weilan.language_ingress.distribution_profile import WordDistributionProfile
from weilan.language_ingress.embedding_provider import (
    REAL_MODEL_REF,
    SentenceEmbeddingProvider,
    cosine,
    select_real_provider,
)
from weilan.language_ingress.marker_lexicon import NOMINAL_INTRO, PREDICATIVE_CHAIN, is_marker
from weilan.language_ingress.role_rules import RoleCandidate, generate_role_candidates
from weilan.memory.type_clusters import TypeOccurrence, occurrence_similarity


PROGRAM = "M6B-STRUCTURE-ENCODING-PROBE-0"
VERSION = "m6b_structure_encoding_probe_0.v1"
ROOT = Path(__file__).resolve().parents[2]
PROBE_PATH = ROOT / "corpus" / "m6b_structure_encoding_probe_0_probe_set.jsonl"
DEFAULT_SOURCE = ROOT / "corpus" / "external" / "zho_news_2007-2009_1M-sentences.txt"
OUTPUT_DIR = ROOT / "memory_store" / "m6b_structure_encoding_probe_0"

EXPECTED_PROVIDER_KIND = f"st:{REAL_MODEL_REF}"
GRANULARITIES = ("g1", "g2", "g3")
PROFILE_PROVENANCE_FIELDS = ("tokens",)
TARGET_CANDIDATE_RULE = "unique_target_token_and_source_or_target_term_equality_v1"
SOURCE_DECODER = "leipzig_id_tab_space_tokens_v1"

WINDOW_RADIUS = 3
TOP_K_NEIGHBORS = 32
SUPPORT_K = 3.0
MIN_EDGE_SUPPORT = 2
DIRECT_MASS = 0.25
EXPANDED_MASS = 0.75
K_MIN = 6
AUC_MARGIN = 0.25
AUC_GATE = 0.5 + AUC_MARGIN
CONV_TOL = 0.03
SLOPE_TOL = 0.01
PLATEAU_TOL = 0.01
TAIL_POINTS = 2
MIN_SURFACE_EXPOSURE = 6
MIN_ANCHOR_SUPPORT = 0.50
PILOT_FRACTION_GATE = 2.0 / 3.0
BOOTSTRAP_REPS = 128
DEFAULT_N_CHECKPOINTS = (1_000_000, 2_000_000, 4_000_000, 8_000_000, 16_000_000)
DEFAULT_ORDER_SEEDS = (17, 43)


class StructureProbeError(Exception):
    """Fail-closed engineering or input-contract error."""


@dataclass(frozen=True)
class ProbeView:
    """Label-free production view of one target occurrence."""

    ref: str
    text: str
    tokens: Tuple[str, ...]
    surface: str
    target_token_index: int


@dataclass(frozen=True)
class ProbeOracle:
    """Audit-only label kept outside every production encoder/profile API."""

    ref: str
    surface: str
    sense: str


@dataclass(frozen=True)
class BackgroundUnit:
    source_ref: str
    unit_index: int
    tokens: Tuple[str, ...]


@dataclass(frozen=True)
class LabelFreeProfiles:
    """Profiles plus machine-checked provenance; naked mappings are rejected."""

    values: Mapping[str, WordDistributionProfile]
    provenance_fields: Tuple[str, ...] = PROFILE_PROVENANCE_FIELDS


@dataclass
class ProfileAccumulator:
    """Incremental equivalent of distribution_profile.build_profiles.

    It accepts token observations only.  Provenance is validated separately and
    written to the receipt so labels cannot be silently introduced as a third
    input to role-candidate generation.
    """

    allowed_words: frozenset[str]
    occurrences: Counter = field(default_factory=Counter)
    after_predicative: Counter = field(default_factory=Counter)
    after_nominal: Counter = field(default_factory=Counter)

    def ingest(self, tokens: Sequence[str]) -> None:
        for index, word in enumerate(tokens):
            if word not in self.allowed_words or is_marker(word):
                continue
            self.occurrences[word] += 1
            if index == 0:
                continue
            previous = tokens[index - 1]
            if previous in PREDICATIVE_CHAIN:
                self.after_predicative[word] += 1
            if previous in NOMINAL_INTRO:
                self.after_nominal[word] += 1

    def materialize(self) -> LabelFreeProfiles:
        return LabelFreeProfiles(
            values={
                word: WordDistributionProfile(
                    word=word,
                    occurrence_count=int(self.occurrences.get(word, 0)),
                    after_predicative_count=int(self.after_predicative.get(word, 0)),
                    after_nominal_intro_count=int(self.after_nominal.get(word, 0)),
                )
                for word in sorted(self.allowed_words)
            }
        )


@dataclass
class BackgroundIndex:
    """Incremental sparse co-occurrence index restricted to probe anchors."""

    anchor_vocabulary: frozenset[str]
    radius: int = WINDOW_RADIUS
    token_count: int = 0
    unit_count: int = 0
    document_frequency: Counter = field(default_factory=Counter)
    edge_counts_by_anchor: Dict[str, Counter] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    anchor_channel_counts: Counter = field(default_factory=Counter)
    target_channel_counts: Counter = field(default_factory=Counter)
    channel_events: Counter = field(default_factory=Counter)
    surface_counts: Counter = field(default_factory=Counter)
    _association_cache: Dict[str, Tuple[Tuple[str, str, float, int], ...]] = field(
        default_factory=dict, repr=False
    )

    def ingest(self, tokens: Sequence[str], tracked_surfaces: frozenset[str]) -> None:
        self._association_cache.clear()
        token_tuple = tuple(tokens)
        self.token_count += len(token_tuple)
        self.unit_count += 1
        unit_counts = Counter(token_tuple)
        for token in unit_counts:
            self.document_frequency[token] += 1
        for surface in tracked_surfaces:
            self.surface_counts[surface] += unit_counts.get(surface, 0)
        for index, anchor in enumerate(token_tuple):
            if anchor not in self.anchor_vocabulary:
                continue
            lower = max(0, index - self.radius)
            upper = min(len(token_tuple), index + self.radius + 1)
            for neighbor_index in range(lower, upper):
                if neighbor_index == index:
                    continue
                target = token_tuple[neighbor_index]
                offset = neighbor_index - index
                channel = f"R{offset}" if offset > 0 else f"L{-offset}"
                self.edge_counts_by_anchor[anchor][(channel, target)] += 1
                self.anchor_channel_counts[(anchor, channel)] += 1
                self.target_channel_counts[(channel, target)] += 1
                self.channel_events[channel] += 1

    def association_rows(self, anchor: str) -> Tuple[Tuple[str, str, float, int], ...]:
        cached = self._association_cache.get(anchor)
        if cached is not None:
            return cached
        rows: List[Tuple[str, str, float, int]] = []
        for (channel, target), count in self.edge_counts_by_anchor.get(anchor, {}).items():
            if count < MIN_EDGE_SUPPORT:
                continue
            denominator = (
                self.anchor_channel_counts[(anchor, channel)]
                * self.target_channel_counts[(channel, target)]
            )
            if denominator <= 0:
                continue
            ratio = (count * self.channel_events[channel]) / denominator
            ppmi = max(0.0, math.log(max(ratio, 1e-300)))
            if ppmi <= 0.0:
                continue
            reliability = count / (count + SUPPORT_K)
            df = self.document_frequency.get(target, 0)
            idf = math.log((1.0 + self.unit_count) / (1.0 + df))
            weight = ppmi * reliability * max(0.0, idf)
            if weight > 0.0:
                rows.append((channel, target, weight, int(count)))
        rows.sort(key=lambda row: (-row[2], row[0], row[1]))
        result = tuple(rows[:TOP_K_NEIGHBORS])
        self._association_cache[anchor] = result
        return result


@dataclass(frozen=True)
class TrendDecision:
    verdict: str
    median_curve: Tuple[float, ...]
    delta_curve: Tuple[float, ...]
    slope: float
    tail_slope: float
    order_slopes: Tuple[float, ...]
    order_consistent: bool


def canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def json_sha256(value: object) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_profile_provenance(fields: Sequence[str]) -> None:
    if tuple(fields) != PROFILE_PROVENANCE_FIELDS:
        raise StructureProbeError(
            f"profile provenance must be exactly {PROFILE_PROVENANCE_FIELDS}, got {tuple(fields)}"
        )


def _parse_probe_row(row: Mapping[str, object]) -> Tuple[ProbeView, ProbeOracle]:
    required = {"ref", "text", "tokens", "surface", "target_token_index", "sense"}
    missing = required - set(row)
    if missing:
        raise StructureProbeError(f"probe row missing fields: {sorted(missing)}")
    tokens = tuple(str(token) for token in row["tokens"])
    target_index = int(row["target_token_index"])
    surface = str(row["surface"])
    if not (0 <= target_index < len(tokens)):
        raise StructureProbeError(f"target_token_index out of range for {row['ref']}")
    if tokens[target_index] != surface:
        raise StructureProbeError(
            f"target token mismatch for {row['ref']}: {tokens[target_index]!r} != {surface!r}"
        )
    if tokens.count(surface) != 1:
        raise StructureProbeError(
            f"target surface must occur exactly once for deterministic role alignment: {row['ref']}"
        )
    view = ProbeView(
        ref=str(row["ref"]),
        text=str(row["text"]),
        tokens=tokens,
        surface=surface,
        target_token_index=target_index,
    )
    oracle = ProbeOracle(ref=view.ref, surface=surface, sense=str(row["sense"]))
    return view, oracle


def load_probe_set(path: Path = PROBE_PATH) -> Tuple[Tuple[ProbeView, ...], Tuple[ProbeOracle, ...]]:
    views: List[ProbeView] = []
    oracles: List[ProbeOracle] = []
    refs = set()
    for line_number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            view, oracle = _parse_probe_row(row)
        except Exception as exc:
            raise StructureProbeError(f"invalid probe row {line_number}: {exc}") from exc
        if view.ref in refs:
            raise StructureProbeError(f"duplicate probe ref: {view.ref}")
        refs.add(view.ref)
        views.append(view)
        oracles.append(oracle)
    counts: Counter = Counter((oracle.surface, oracle.sense) for oracle in oracles)
    thin = sorted(key for key, count in counts.items() if count < K_MIN)
    if thin:
        raise StructureProbeError(f"probe sense groups below K_MIN={K_MIN}: {thin}")
    return tuple(views), tuple(oracles)


def view_manifest(views: Sequence[ProbeView]) -> Dict[str, object]:
    """Auditable proof that production views carry no oracle label field."""

    fields = tuple(ProbeView.__dataclass_fields__)
    if "sense" in fields:
        raise StructureProbeError("ProbeView illegally contains sense")
    return {
        "view_fields": list(fields),
        "sense_present": False,
        "profile_provenance_fields": list(PROFILE_PROVENANCE_FIELDS),
        "target_candidate_rule": TARGET_CANDIDATE_RULE,
        "view_sha256": json_sha256([asdict(view) for view in views]),
    }


def probe_profile_words(views: Sequence[ProbeView]) -> frozenset[str]:
    return frozenset(token for view in views for token in view.tokens if not is_marker(token))


def local_anchors(view: ProbeView, granularity: str) -> Tuple[Tuple[str, str, float], ...]:
    if granularity not in GRANULARITIES:
        raise StructureProbeError(f"unknown granularity: {granularity}")
    rows: List[Tuple[str, str, float]] = []
    radius = 1 if granularity == "g1" else WINDOW_RADIUS
    for offset in range(1, radius + 1):
        left = view.target_token_index - offset
        right = view.target_token_index + offset
        if left >= 0 and not is_marker(view.tokens[left]):
            rows.append((f"L{offset}", view.tokens[left], 1.0))
        if right < len(view.tokens) and not is_marker(view.tokens[right]):
            rows.append((f"R{offset}", view.tokens[right], 1.0))
    return tuple(rows)


def candidate_involves_target(candidate: RoleCandidate, view: ProbeView) -> bool:
    """Exact target rule: unique target token and term equality.

    RoleCandidate lacks token indexes.  Probe validation therefore requires a
    unique surface token; under that invariant source/target term equality is
    equivalent to landing on ``target_token_index``.
    """

    if view.tokens.count(view.surface) != 1:
        raise StructureProbeError("target-candidate rule requires a unique target surface token")
    return candidate.source_term == view.surface or candidate.target_term == view.surface


def target_role_candidates(
    view: ProbeView,
    profiles: LabelFreeProfiles,
    sentence_index: int,
) -> Tuple[RoleCandidate, ...]:
    if not isinstance(profiles, LabelFreeProfiles):
        raise StructureProbeError("role candidates require LabelFreeProfiles, not a naked mapping")
    validate_profile_provenance(profiles.provenance_fields)
    candidates = generate_role_candidates(
        sentence_index=sentence_index,
        text=" ".join(view.tokens),
        profiles=dict(profiles.values),
    )
    selected = [
        candidate
        for candidate in candidates
        if candidate.role_type != "unknown_or_defer" and candidate_involves_target(candidate, view)
    ]
    return tuple(sorted(selected, key=lambda candidate: candidate.candidate_id))


def all_anchor_vocabulary(views: Sequence[ProbeView]) -> frozenset[str]:
    # Include every observable probe token so profile-driven role branches at a
    # later N cannot introduce a partner term that the background index omitted.
    anchors = set(probe_profile_words(views))
    empty_profiles = LabelFreeProfiles(values={
        word: WordDistributionProfile(word, 0, 0, 0)
        for word in probe_profile_words(views)
    })
    for index, view in enumerate(views):
        for granularity in ("g1", "g2"):
            anchors.update(token for _, token, _ in local_anchors(view, granularity))
        for candidate in target_role_candidates(view, empty_profiles, index):
            partner = candidate.target_term if candidate.source_term == view.surface else candidate.source_term
            if partner and partner != "unknown":
                anchors.add(partner)
    return frozenset(anchors)


def _normalize_channel(rows: MutableMapping[str, float], mass: float) -> Dict[str, float]:
    total = sum(max(0.0, value) for value in rows.values())
    if total <= 0.0:
        return {}
    return {key: mass * max(0.0, value) / total for key, value in rows.items() if value > 0.0}


def encode_probe(
    view: ProbeView,
    index: BackgroundIndex,
    granularity: str,
    profiles: LabelFreeProfiles,
    sentence_index: int = 0,
) -> Dict[str, float]:
    """Build a per-occurrence sparse relation map; no oracle label is accepted."""

    anchors = list(local_anchors(view, granularity))
    if granularity == "g3":
        for candidate in target_role_candidates(view, profiles, sentence_index):
            if candidate.source_term == view.surface:
                direction, partner = "out", candidate.target_term
            else:
                direction, partner = "in", candidate.source_term
            anchors.append((f"role:{candidate.role_type}:{direction}", partner, candidate.prior))
    direct: Dict[str, float] = defaultdict(float)
    expanded: Dict[str, float] = defaultdict(float)
    for local_channel, anchor, anchor_weight in anchors:
        direct[f"direct|{local_channel}|{anchor}"] += anchor_weight
        for background_channel, target, association, _count in index.association_rows(anchor):
            key = f"expanded|{local_channel}|{background_channel}|{target}"
            expanded[key] += anchor_weight * association
    result = _normalize_channel(direct, DIRECT_MASS if expanded else 1.0)
    result.update(_normalize_channel(expanded, EXPANDED_MASS))
    return dict(sorted(result.items()))


def weighted_jaccard(left: Mapping[str, float], right: Mapping[str, float]) -> float:
    keys = set(left) | set(right)
    if not keys:
        return 0.0
    numerator = sum(min(float(left.get(key, 0.0)), float(right.get(key, 0.0))) for key in keys)
    denominator = sum(max(float(left.get(key, 0.0)), float(right.get(key, 0.0))) for key in keys)
    return numerator / denominator if denominator > 0.0 else 0.0


def build_type_occurrence(view: ProbeView, sentence_index: int) -> TypeOccurrence:
    context = tuple(
        token
        for index, token in enumerate(view.tokens)
        if index != view.target_token_index and not is_marker(token)
    )
    return TypeOccurrence(
        occurrence_ref=view.ref,
        surface=view.surface,
        sentence_index=sentence_index,
        sentence_text=view.text,
        context_tokens=context,
    )


def baseline_pair_scores(
    views: Sequence[ProbeView],
    provider: SentenceEmbeddingProvider,
) -> Dict[str, Dict[Tuple[str, str], float]]:
    occurrences = {
        view.ref: build_type_occurrence(view, index)
        for index, view in enumerate(views)
    }
    t1: Dict[Tuple[str, str], float] = {}
    t2: Dict[Tuple[str, str], float] = {}
    vectors = {view.ref: provider.vector(view.text) for view in views}
    for left_index, left in enumerate(views):
        for right in views[left_index + 1:]:
            if left.surface != right.surface:
                continue
            key = tuple(sorted((left.ref, right.ref)))
            t1[key] = cosine(tuple(vectors[left.ref]), tuple(vectors[right.ref]))
            t2[key] = occurrence_similarity(
                occurrences[left.ref], occurrences[right.ref], provider
            )
    return {"embedding_only": t1, "blended_pairwise": t2}


def structure_pair_scores(
    views: Sequence[ProbeView],
    index: BackgroundIndex,
    granularity: str,
    profiles: LabelFreeProfiles,
) -> Tuple[Dict[Tuple[str, str], float], Dict[str, Dict[str, float]]]:
    encodings = {
        view.ref: encode_probe(view, index, granularity, profiles, sentence_index=i)
        for i, view in enumerate(views)
    }
    scores: Dict[Tuple[str, str], float] = {}
    for left_index, left in enumerate(views):
        for right in views[left_index + 1:]:
            if left.surface != right.surface:
                continue
            key = tuple(sorted((left.ref, right.ref)))
            scores[key] = weighted_jaccard(encodings[left.ref], encodings[right.ref])
    return scores, encodings


def auc_from_lists(within: Sequence[float], cross: Sequence[float]) -> float:
    if not within or not cross:
        return 0.5
    wins = 0.0
    for within_value in within:
        for cross_value in cross:
            if within_value > cross_value:
                wins += 1.0
            elif within_value == cross_value:
                wins += 0.5
    return wins / (len(within) * len(cross))


def bootstrap_auc_interval(
    pair_scores: Mapping[Tuple[str, str], float],
    oracles: Sequence[ProbeOracle],
    surface: str,
    repetitions: int,
    seed: int,
) -> Tuple[float, float]:
    """Occurrence-level, sense-stratified bootstrap interval for one surface."""

    by_sense: Dict[str, List[str]] = defaultdict(list)
    for oracle in oracles:
        if oracle.surface == surface:
            by_sense[oracle.sense].append(oracle.ref)
    if len(by_sense) < 2 or repetitions <= 0:
        return (0.0, 1.0)
    rng = random.Random(seed)
    samples: List[float] = []

    def score(left: str, right: str) -> Optional[float]:
        if left == right:
            # A duplicate bootstrap draw is one observed occurrence repeated,
            # not evidence for a new self-pair; omit it from the U-statistic.
            return None
        return pair_scores.get(tuple(sorted((left, right))))

    senses = sorted(by_sense)
    for _ in range(repetitions):
        sampled = {
            sense: [rng.choice(refs) for _ in refs]
            for sense, refs in by_sense.items()
        }
        within: List[float] = []
        for sense in senses:
            refs = sampled[sense]
            for left_index in range(len(refs)):
                for right_index in range(left_index + 1, len(refs)):
                    value = score(refs[left_index], refs[right_index])
                    if value is not None:
                        within.append(value)
        cross: List[float] = []
        for left_sense_index in range(len(senses)):
            for right_sense_index in range(left_sense_index + 1, len(senses)):
                for left in sampled[senses[left_sense_index]]:
                    for right in sampled[senses[right_sense_index]]:
                        value = score(left, right)
                        if value is not None:
                            cross.append(value)
        if within and cross:
            samples.append(auc_from_lists(within, cross))
    if not samples:
        return (0.0, 1.0)
    return (_percentile(samples, 5.0), _percentile(samples, 95.0))


def _percentile(values: Sequence[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    position = (len(ordered) - 1) * q / 100.0
    low = math.floor(position)
    high = math.ceil(position)
    if low == high:
        return ordered[low]
    fraction = position - low
    return ordered[low] * (1.0 - fraction) + ordered[high] * fraction


def score_metrics(
    pair_scores: Mapping[Tuple[str, str], float],
    oracles: Sequence[ProbeOracle],
    *,
    bootstrap_repetitions: int = 0,
    bootstrap_seed: int = 0,
) -> Dict[str, object]:
    oracle_by_ref = {oracle.ref: oracle for oracle in oracles}
    per_surface_values: Dict[str, Dict[str, List[float]]] = defaultdict(
        lambda: {"within": [], "cross": []}
    )
    for (left_ref, right_ref), score in pair_scores.items():
        left = oracle_by_ref[left_ref]
        right = oracle_by_ref[right_ref]
        if left.surface != right.surface:
            continue
        bucket = "within" if left.sense == right.sense else "cross"
        per_surface_values[left.surface][bucket].append(float(score))
    per_surface: Dict[str, Dict[str, object]] = {}
    for surface, values in sorted(per_surface_values.items()):
        within = values["within"]
        cross = values["cross"]
        auc = auc_from_lists(within, cross)
        surface_seed = int.from_bytes(
            hashlib.sha256(f"{bootstrap_seed}:{surface}".encode("utf-8")).digest()[:8],
            "big",
        )
        auc_ci_low, auc_ci_high = bootstrap_auc_interval(
            pair_scores,
            oracles,
            surface,
            bootstrap_repetitions,
            surface_seed,
        )
        within_low = _percentile(within, 10.0)
        cross_high = _percentile(cross, 90.0)
        per_surface[surface] = {
            "auc": auc,
            "auc_ci_low": auc_ci_low,
            "auc_ci_high": auc_ci_high,
            "auc_separable": (
                auc_ci_low >= AUC_GATE if bootstrap_repetitions > 0 else auc >= AUC_GATE
            ),
            "within_low": within_low,
            "cross_high": cross_high,
            "local_gap_diagnostic": within_low - cross_high,
            "mean_within": statistics.fmean(within) if within else 0.0,
            "mean_cross": statistics.fmean(cross) if cross else 0.0,
            "n_within": len(within),
            "n_cross": len(cross),
        }
    auc_values = [float(row["auc"]) for row in per_surface.values()]
    return {
        "auc_median": statistics.median(auc_values) if auc_values else 0.5,
        "separable_fraction": (
            sum(bool(row["auc_separable"]) for row in per_surface.values()) / len(per_surface)
            if per_surface else 0.0
        ),
        "per_surface": per_surface,
    }


def anchor_support(
    view: ProbeView,
    index: BackgroundIndex,
    granularity: str,
    profiles: LabelFreeProfiles,
    sentence_index: int,
) -> Dict[str, object]:
    anchors = list(local_anchors(view, granularity))
    if granularity == "g3":
        for candidate in target_role_candidates(view, profiles, sentence_index):
            partner = candidate.target_term if candidate.source_term == view.surface else candidate.source_term
            anchors.append((f"role:{candidate.role_type}", partner, candidate.prior))
    supported = sum(bool(index.association_rows(anchor)) for _, anchor, _ in anchors)
    fraction = supported / len(anchors) if anchors else 0.0
    return {"anchor_count": len(anchors), "supported_count": supported, "fraction": fraction}


def theil_sen_slope(xs: Sequence[float], ys: Sequence[float]) -> float:
    slopes = []
    for left in range(len(xs)):
        for right in range(left + 1, len(xs)):
            if xs[right] != xs[left]:
                slopes.append((ys[right] - ys[left]) / (xs[right] - xs[left]))
    return statistics.median(slopes) if slopes else 0.0


def classify_trend(
    checkpoints: Sequence[int],
    t2_auc: float,
    curves_by_order: Mapping[str, Sequence[float]],
    *,
    exposure_sufficient: bool = True,
) -> TrendDecision:
    if len(checkpoints) < 4 or not curves_by_order:
        return TrendDecision("exposure_insufficient", (), (), 0.0, 0.0, (), False)
    lengths = {len(values) for values in curves_by_order.values()}
    if lengths != {len(checkpoints)}:
        raise StructureProbeError("trend curves must align with checkpoints")
    xs = [math.log2(value) for value in checkpoints]
    order_slopes = tuple(
        theil_sen_slope(xs, list(values)) for values in curves_by_order.values()
    )
    positive = sum(value > SLOPE_TOL for value in order_slopes)
    nonpositive = sum(value <= SLOPE_TOL for value in order_slopes)
    order_consistent = max(positive, nonpositive) / len(order_slopes) >= 0.75
    median_curve = tuple(
        statistics.median(values[index] for values in curves_by_order.values())
        for index in range(len(checkpoints))
    )
    delta = tuple(t2_auc - value for value in median_curve)
    slope = theil_sen_slope(xs, median_curve)
    tail_count = min(TAIL_POINTS, len(xs))
    tail_slope = theil_sen_slope(xs[-tail_count:], median_curve[-tail_count:])
    if not exposure_sufficient or not order_consistent:
        verdict = "exposure_insufficient"
    elif all(value <= AUC_GATE for value in median_curve) and slope <= SLOPE_TOL:
        verdict = "flat_dead"
    elif all(value < -CONV_TOL for value in delta[-tail_count:]) and abs(tail_slope) <= PLATEAU_TOL:
        verdict = "exceeds_blended"
    elif all(abs(value) <= CONV_TOL for value in delta[-tail_count:]) and abs(tail_slope) <= PLATEAU_TOL:
        verdict = "converging_to_blended"
    elif abs(tail_slope) <= PLATEAU_TOL and delta[-1] > CONV_TOL:
        verdict = "plateaued_below_blended"
    elif slope > SLOPE_TOL and delta[-1] > CONV_TOL:
        verdict = "structure_signal_growing"
    else:
        verdict = "exposure_insufficient"
    return TrendDecision(
        verdict=verdict,
        median_curve=median_curve,
        delta_curve=delta,
        slope=slope,
        tail_slope=tail_slope,
        order_slopes=order_slopes,
        order_consistent=order_consistent,
    )


def pilot_authorized(verdict: str, separable_fraction: float) -> bool:
    return (
        verdict in {"structure_signal_growing", "converging_to_blended", "exceeds_blended"}
        and separable_fraction >= PILOT_FRACTION_GATE
    )


def decode_leipzig_source(path: Path) -> Tuple[BackgroundUnit, ...]:
    units: List[BackgroundUnit] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            line = line.rstrip("\r\n")
            if not line:
                continue
            if "\t" not in line:
                raise StructureProbeError(f"source line {line_number} missing Leipzig id tab")
            source_id, text = line.split("\t", 1)
            tokens = tuple(text.split())
            if not tokens:
                continue
            units.append(BackgroundUnit(str(source_id), line_number, tokens))
    if not units:
        raise StructureProbeError("background source decoded no units")
    return tuple(units)


def staged_source_units(
    staging_manifest: Mapping[str, object],
    source_path: Path,
    decoder: str = SOURCE_DECODER,
) -> Tuple[BackgroundUnit, ...]:
    if decoder != SOURCE_DECODER:
        raise StructureProbeError(f"unsupported source decoder: {decoder}")
    sources = list(staging_manifest.get("sources", []))
    matches = [row for row in sources if Path(str(row.get("path"))).resolve() == Path(source_path).resolve()]
    if len(matches) != 1:
        raise StructureProbeError("staging manifest must contain the selected source exactly once")
    expected_hash = str(matches[0].get("sha256", ""))
    actual_hash = file_sha256(source_path)
    if expected_hash != actual_hash:
        raise StructureProbeError("staged source hash mismatch")
    return decode_leipzig_source(source_path)


def ordered_unit_indexes(count: int, seed: Optional[int]) -> Iterator[int]:
    if seed is None:
        yield from range(count)
        return
    rng = random.Random(seed)
    if count <= 1:
        yield from range(count)
        return
    start = rng.randrange(count)
    step = rng.randrange(1, count)
    while math.gcd(step, count) != 1:
        step = (step + 1) % count or 1
    for offset in range(count):
        yield (start + offset * step) % count


def _round_metrics(value: object) -> object:
    if isinstance(value, float):
        return round(value, 8)
    if isinstance(value, dict):
        return {key: _round_metrics(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_round_metrics(item) for item in value]
    return value


def run_order(
    units: Sequence[BackgroundUnit],
    order_id: str,
    seed: Optional[int],
    checkpoints: Sequence[int],
    views: Sequence[ProbeView],
    oracles: Sequence[ProbeOracle],
    baseline_metrics: Mapping[str, object],
    progress: bool = False,
) -> Dict[str, object]:
    tracked_surfaces = frozenset(view.surface for view in views)
    anchor_vocab = all_anchor_vocabulary(views)
    index = BackgroundIndex(anchor_vocab)
    profile_accumulator = ProfileAccumulator(probe_profile_words(views))
    checkpoint_set = tuple(sorted(int(value) for value in checkpoints))
    next_checkpoint = 0
    snapshots: List[Dict[str, object]] = []
    if progress:
        print(f"[order] {order_id}: start units={len(units)} checkpoints={list(checkpoint_set)}", flush=True)
    for unit_index in ordered_unit_indexes(len(units), seed):
        unit = units[unit_index]
        index.ingest(unit.tokens, tracked_surfaces)
        profile_accumulator.ingest(unit.tokens)
        while next_checkpoint < len(checkpoint_set) and index.token_count >= checkpoint_set[next_checkpoint]:
            target_n = checkpoint_set[next_checkpoint]
            profiles = profile_accumulator.materialize()
            granularity_rows: Dict[str, object] = {}
            for granularity in GRANULARITIES:
                pair_scores, encodings = structure_pair_scores(
                    views, index, granularity, profiles
                )
                metrics = score_metrics(
                    pair_scores,
                    oracles,
                    bootstrap_repetitions=BOOTSTRAP_REPS,
                    bootstrap_seed=(seed or 0) + target_n + GRANULARITIES.index(granularity),
                )
                supports = {
                    view.ref: anchor_support(view, index, granularity, profiles, i)
                    for i, view in enumerate(views)
                }
                per_surface_support: Dict[str, float] = {}
                for surface in tracked_surfaces:
                    fractions = [
                        float(supports[view.ref]["fraction"])
                        for view in views if view.surface == surface
                    ]
                    per_surface_support[surface] = min(fractions) if fractions else 0.0
                exposure = {
                    surface: {
                        "n_surface": int(index.surface_counts.get(surface, 0)),
                        "min_anchor_support": per_surface_support[surface],
                        "sufficient": bool(
                            index.surface_counts.get(surface, 0) >= MIN_SURFACE_EXPOSURE
                            and per_surface_support[surface] >= MIN_ANCHOR_SUPPORT
                        ),
                    }
                    for surface in sorted(tracked_surfaces)
                }
                granularity_rows[granularity] = {
                    "metrics": metrics,
                    "exposure": exposure,
                    "encoding_hash": json_sha256(encodings),
                    "encoding_nonzero": {ref: len(vector) for ref, vector in encodings.items()},
                }
            snapshots.append({
                "checkpoint_target_n": target_n,
                "observed_token_count": index.token_count,
                "observed_unit_count": index.unit_count,
                "surface_counts": dict(sorted(index.surface_counts.items())),
                "granularities": granularity_rows,
            })
            if progress:
                print(
                    f"[order] {order_id}: checkpoint {target_n} "
                    f"observed_tokens={index.token_count} units={index.unit_count}",
                    flush=True,
                )
            next_checkpoint += 1
        if next_checkpoint >= len(checkpoint_set):
            break
    result = {
        "order_id": order_id,
        "seed": seed,
        "checkpoints": snapshots,
        "complete": len(snapshots) == len(checkpoint_set),
        "baseline_metrics": baseline_metrics,
    }
    if progress:
        print(f"[order] {order_id}: complete={result['complete']}", flush=True)
    return result


def build_report(
    views: Sequence[ProbeView],
    oracles: Sequence[ProbeOracle],
    provider: SentenceEmbeddingProvider,
    units: Sequence[BackgroundUnit],
    staging_manifest: Mapping[str, object],
    checkpoints: Sequence[int],
    order_seeds: Sequence[int],
    progress: bool = False,
) -> Dict[str, object]:
    provider_kind = getattr(provider, "provider_kind", "unknown")
    if provider_kind != EXPECTED_PROVIDER_KIND:
        raise StructureProbeError(
            f"provider fail-closed: {provider_kind!r} != {EXPECTED_PROVIDER_KIND!r}"
        )
    validate_profile_provenance(PROFILE_PROVENANCE_FIELDS)
    baseline_scores = baseline_pair_scores(views, provider)
    baseline_metrics = {
        name: score_metrics(
            scores,
            oracles,
            bootstrap_repetitions=BOOTSTRAP_REPS,
            bootstrap_seed=1000 + index,
        )
        for index, (name, scores) in enumerate(baseline_scores.items())
    }
    orders = [("original", None)] + [(f"seed_{seed}", int(seed)) for seed in order_seeds]
    order_reports = [
        run_order(
            units,
            order_id,
            seed,
            checkpoints,
            views,
            oracles,
            baseline_metrics,
            progress=progress,
        )
        for order_id, seed in orders
    ]
    trend_rows: Dict[str, object] = {}
    t2_auc = float(baseline_metrics["blended_pairwise"]["auc_median"])
    for granularity in GRANULARITIES:
        curves: Dict[str, List[float]] = {}
        final_fractions = []
        exposure_sufficient = True
        for order_report in order_reports:
            values = []
            for snapshot in order_report["checkpoints"]:
                row = snapshot["granularities"][granularity]
                values.append(float(row["metrics"]["auc_median"]))
                if snapshot is order_report["checkpoints"][-1]:
                    final_fractions.append(float(row["metrics"]["separable_fraction"]))
                    sufficient_count = sum(
                        bool(value["sufficient"]) for value in row["exposure"].values()
                    )
                    exposure_sufficient &= sufficient_count >= math.ceil(
                        len(row["exposure"]) * PILOT_FRACTION_GATE
                    )
            curves[str(order_report["order_id"])] = values
            exposure_sufficient &= bool(order_report["complete"])
        decision = classify_trend(
            checkpoints,
            t2_auc,
            curves,
            exposure_sufficient=exposure_sufficient,
        )
        terminal_fraction = statistics.median(final_fractions) if final_fractions else 0.0
        trend_rows[granularity] = {
            **asdict(decision),
            "terminal_separable_fraction": terminal_fraction,
            "pilot_authorized": pilot_authorized(decision.verdict, terminal_fraction),
        }
    report = {
        "program": PROGRAM,
        "version": VERSION,
        "status": "characterize_only",
        "provider_kind": provider_kind,
        "profile_provenance": {
            "fields": list(PROFILE_PROVENANCE_FIELDS),
            "labels_allowed": False,
        },
        "target_candidate_rule": TARGET_CANDIDATE_RULE,
        "probe_view_contract": view_manifest(views),
        "probe_count": len(views),
        "probe_surface_count": len(set(view.surface for view in views)),
        "staging_manifest": staging_manifest,
        "source_decoder": SOURCE_DECODER,
        "checkpoints": list(checkpoints),
        "order_seeds": list(order_seeds),
        "constants": {
            "window_radius": WINDOW_RADIUS,
            "top_k_neighbors": TOP_K_NEIGHBORS,
            "support_k": SUPPORT_K,
            "min_edge_support": MIN_EDGE_SUPPORT,
            "direct_mass": DIRECT_MASS,
            "expanded_mass": EXPANDED_MASS,
            "auc_gate": AUC_GATE,
            "conv_tol": CONV_TOL,
            "slope_tol": SLOPE_TOL,
            "plateau_tol": PLATEAU_TOL,
            "tail_points": TAIL_POINTS,
            "min_surface_exposure": MIN_SURFACE_EXPOSURE,
            "min_anchor_support": MIN_ANCHOR_SUPPORT,
            "pilot_fraction_gate": PILOT_FRACTION_GATE,
            "bootstrap_repetitions": BOOTSTRAP_REPS,
        },
        "baseline_metrics": baseline_metrics,
        "orders": order_reports,
        "trends": trend_rows,
        "scope": {
            "wir_used": False,
            "kernel_used": False,
            "scheduler_records_generated": False,
            "sense_used_by_encoder": False,
            "sense_used_by_profiles": False,
        },
    }
    rounded = _round_metrics(report)
    rounded["report_hash"] = json_sha256(rounded)
    return rounded


def write_report(report: Mapping[str, object], output_path: Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    document = dict(report)
    document.pop("report_hash", None)
    document["report_hash"] = json_sha256(document)
    payload = json.dumps(document, ensure_ascii=False, indent=2)
    temporary = output.with_suffix(output.suffix + ".tmp")
    temporary.write_text(payload, encoding="utf-8")
    temporary.replace(output)
    output.with_suffix(output.suffix + ".sha256").write_text(
        hashlib.sha256(payload.encode("utf-8")).hexdigest(), encoding="utf-8"
    )
    return output


def parse_int_csv(value: str) -> Tuple[int, ...]:
    return tuple(int(item.strip()) for item in value.split(",") if item.strip())


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=PROGRAM)
    parser.add_argument("--probe", type=Path, default=PROBE_PATH)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument(
        "--output", type=Path, default=OUTPUT_DIR / "structure_encoding_probe_report.json"
    )
    parser.add_argument(
        "--checkpoints", default=",".join(str(value) for value in DEFAULT_N_CHECKPOINTS)
    )
    parser.add_argument(
        "--order-seeds", default=",".join(str(value) for value in DEFAULT_ORDER_SEEDS)
    )
    args = parser.parse_args(argv)
    started = time.perf_counter()
    try:
        print(f"[stage] probe={args.probe}", flush=True)
        views, oracles = load_probe_set(args.probe)
        print(f"[stage] inventory+hash source={args.source}", flush=True)
        staging = build_staging_manifest([args.source], max_samples=3)
        print("[stage] decode full readonly source", flush=True)
        units = staged_source_units(staging, args.source)
        print(f"[stage] decoded_units={len(units)}; load provider", flush=True)
        provider = select_real_provider()
        print(f"[stage] provider={getattr(provider, 'provider_kind', 'unknown')}; run orders", flush=True)
        report = build_report(
            views,
            oracles,
            provider,
            units,
            staging,
            parse_int_csv(args.checkpoints),
            parse_int_csv(args.order_seeds),
            progress=True,
        )
        report["execution_wall_seconds"] = round(time.perf_counter() - started, 3)
        path = write_report(report, args.output)
    except Exception as exc:
        print(f"VERDICT: blocked_engineering ({exc})")
        return 2
    print(f"report: {path}")
    for granularity, row in report["trends"].items():
        print(
            f"{granularity}: {row['verdict']} "
            f"fraction={row['terminal_separable_fraction']:.3f} "
            f"authorize={row['pilot_authorized']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "AUC_GATE",
    "BackgroundIndex",
    "BackgroundUnit",
    "EXPECTED_PROVIDER_KIND",
    "GRANULARITIES",
    "LabelFreeProfiles",
    "PILOT_FRACTION_GATE",
    "PROFILE_PROVENANCE_FIELDS",
    "PROBE_PATH",
    "ProbeOracle",
    "ProbeView",
    "ProfileAccumulator",
    "StructureProbeError",
    "TARGET_CANDIDATE_RULE",
    "TrendDecision",
    "all_anchor_vocabulary",
    "anchor_support",
    "auc_from_lists",
    "baseline_pair_scores",
    "build_report",
    "candidate_involves_target",
    "classify_trend",
    "decode_leipzig_source",
    "encode_probe",
    "load_probe_set",
    "local_anchors",
    "ordered_unit_indexes",
    "pilot_authorized",
    "probe_profile_words",
    "score_metrics",
    "staged_source_units",
    "structure_pair_scores",
    "target_role_candidates",
    "theil_sen_slope",
    "validate_profile_provenance",
    "view_manifest",
    "weighted_jaccard",
    "write_report",
]
