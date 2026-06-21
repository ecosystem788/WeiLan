"""Build the M6B real cross-domain homograph pressure corpus.

The builder reads only real Leipzig source text. Verification buckets remain
lab-side sampling metadata and never enter learning/probe text files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Mapping, MutableMapping, Sequence, Tuple
from urllib.parse import urlparse

from weilan.language_ingress.tokenizer import tokenize


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / "corpus" / "crossdomain_m6b_1" / "config.json"
DEFAULT_OUTPUT = ROOT / "corpus" / "crossdomain_m6b_1"
SAFE_TEXT_KEYS = ("sentence_id", "text", "source_ref")
LEDGER_KEYS = (
    "sentence_id",
    "target_surface",
    "verification_bucket",
    "source",
    "inclusion_reason",
    "tokenization_verified",
    "split",
    "checksum",
)


@dataclass(frozen=True)
class Candidate:
    collection: str
    source_rank: int
    source_line_id: int
    source: str
    source_date: str
    source_host: str
    source_ref: str
    text: str
    target_surface: str
    side: str
    sense: str
    domain: str
    matched_terms: Tuple[str, ...]

    @property
    def candidate_key(self) -> str:
        return f"{self.collection}:{self.source_line_id}"

    @property
    def source_order_key(self) -> Tuple[int, int]:
        return (self.source_rank, self.source_line_id)

    @property
    def main_bucket(self) -> str:
        return f"{self.target_surface}:{self.sense}"

    @property
    def verification_bucket(self) -> str:
        if self.target_surface == "__background__":
            return "background:non_target:diverse_source"
        return f"{self.main_bucket}:{self.domain}"


def _json_dump(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=False) + "\n",
        encoding="utf-8",
    )


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _stable_hash(*parts: object) -> str:
    joined = "\x1f".join(str(part) for part in parts)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


def _normalise_text(text: str) -> str:
    compact = re.sub(r"\s+", "", text).lower()
    compact = re.sub(r"\d+", "#", compact)
    return re.sub(r"[^\w\u3400-\u9fff#]+", "", compact)


def _simhash64(text: str) -> int:
    if len(text) < 3:
        shingles = [text]
    else:
        shingles = [text[index:index + 3] for index in range(len(text) - 2)]
    weights = [0] * 64
    for shingle in shingles:
        value = int.from_bytes(hashlib.blake2b(shingle.encode("utf-8"), digest_size=8).digest(), "big")
        for bit in range(64):
            weights[bit] += 1 if value & (1 << bit) else -1
    fingerprint = 0
    for bit, weight in enumerate(weights):
        if weight >= 0:
            fingerprint |= 1 << bit
    return fingerprint


def _hamming(left: int, right: int) -> int:
    return bin(left ^ right).count("1")


def _host(source: str) -> str:
    host = urlparse(source).netloc.lower()
    return host or "unknown-source"


def _read_config(path: Path) -> dict:
    config = json.loads(path.read_text(encoding="utf-8"))
    if config.get("schema_version") != "m6b_crossdomain_config_v1":
        raise ValueError("unsupported config schema")
    return config


def _resolve(root: Path, configured: str) -> Path:
    path = Path(configured)
    return path if path.is_absolute() else root / path


def _read_sources(path: Path) -> Dict[int, Tuple[str, str]]:
    sources: Dict[int, Tuple[str, str]] = {}
    with path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            parts = raw.rstrip("\n").split("\t")
            if len(parts) < 2:
                continue
            line_id = int(parts[0])
            sources[line_id] = (parts[1], parts[2] if len(parts) > 2 else "")
    return sources


def _read_sentence_source_map(path: Path) -> Dict[int, int]:
    sentence_to_source: Dict[int, int] = {}
    with path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            source_id_text, sentence_id_text = raw.rstrip("\n").split("\t", 1)
            sentence_to_source[int(sentence_id_text)] = int(source_id_text)
    return sentence_to_source


def _iter_sentences(path: Path) -> Iterator[Tuple[int, str]]:
    with path.open("r", encoding="utf-8") as handle:
        for source_order, raw in enumerate(handle, start=1):
            line_id_text, text = raw.rstrip("\n").split("\t", 1)
            line_id = int(line_id_text)
            if source_order != line_id:
                raise ValueError(
                    f"source order mismatch at physical line {source_order}: sentence id {line_id}"
                )
            yield line_id, text


def _segment_text(text: str, mode: str) -> str:
    if mode == "source_presegmented":
        return text
    if mode == "jieba_0.42.1_hmm_false":
        try:
            import jieba
        except ImportError as exc:
            raise RuntimeError(
                "jieba 0.42.1 is required; install corpus/crossdomain_m6b_1/requirements.txt"
            ) from exc
        if getattr(jieba, "__version__", None) != "0.42.1":
            raise RuntimeError(f"unexpected jieba version: {getattr(jieba, '__version__', None)}")
        return " ".join(token for token in jieba.cut(text, HMM=False) if token)
    raise ValueError(f"unsupported segmentation mode: {mode}")


def _classify(
    text: str,
    exact_tokens: frozenset[str],
    config: Mapping[str, object],
) -> List[Tuple[str, str, str, str, Tuple[str, ...]]]:
    compact = re.sub(r"\s+", "", text)
    matches: List[Tuple[str, str, str, str, Tuple[str, ...]]] = []
    surfaces = config["surfaces"]
    assert isinstance(surfaces, dict)
    for surface, surface_config in surfaces.items():
        if surface not in exact_tokens:
            continue
        side_hits: Dict[str, List[Tuple[str, Tuple[str, ...]]]] = {}
        for side in ("a", "b"):
            side_config = surface_config[side]
            domain_hits = []
            for domain, terms in side_config["domains"].items():
                matched = tuple(term for term in terms if term in compact)
                if matched:
                    domain_hits.append((domain, matched))
            if domain_hits:
                side_hits[side] = domain_hits
        if len(side_hits) != 1:
            continue
        side = next(iter(side_hits))
        side_config = surface_config[side]
        ranked = sorted(
            side_hits[side],
            key=lambda item: (-len(item[1]), item[0]),
        )
        domain, matched_terms = ranked[0]
        matches.append((surface, side, side_config["sense"], domain, matched_terms))
    return matches


def collect_candidates(config: Mapping[str, object], root: Path = ROOT) -> Tuple[List[Candidate], dict]:
    candidates: List[Candidate] = []
    background_candidates: List[Candidate] = []
    stats: MutableMapping[str, object] = {
        "sentences_scanned": 0,
        "target_token_sentences": 0,
        "ambiguous_multi_surface_rejected": 0,
        "unclassified_target_token_rejected": 0,
        "candidate_before_dedup": 0,
        "tokenizer_verified_by_surface": Counter(),
        "collections": {},
        "background_reservoir_candidates": 0,
    }
    configured_surfaces = frozenset(config["surfaces"])
    for source_rank, source_config in enumerate(config["sources"]):
        sentences_path = _resolve(root, source_config["sentences"])
        sources_path = _resolve(root, source_config["sources"])
        map_path = _resolve(root, source_config["sentence_source_map"])
        required_paths = (sentences_path, sources_path, map_path)
        if not all(path.exists() for path in required_paths):
            missing = [str(path) for path in required_paths if not path.exists()]
            raise FileNotFoundError("missing real source artifacts: " + ", ".join(missing))
        sources = _read_sources(sources_path)
        sentence_to_source = _read_sentence_source_map(map_path)
        collection = source_config["collection"]
        collection_stats = Counter()
        for line_id, raw_text in _iter_sentences(sentences_path):
            stats["sentences_scanned"] += 1
            collection_stats["sentences_scanned"] += 1
            text = _segment_text(raw_text, source_config["segmentation"])
            tokens = tokenize(text)
            exact_tokens = frozenset(token.text for token in tokens)
            observed = configured_surfaces.intersection(exact_tokens)
            source_id = sentence_to_source.get(line_id)
            source, source_date = sources.get(source_id, ("", ""))
            source_ref = f"{collection}:{line_id}:source={source_id}:{source}"
            if not observed:
                compact_length = len(re.sub(r"\s+", "", text))
                sample_value = int(_stable_hash(config["seed"], "background", collection, line_id), 16)
                if (
                    source
                    and 12 <= compact_length <= 240
                    and sample_value % config["thresholds"]["background_hash_modulus"] == 0
                ):
                    background_candidates.append(
                        Candidate(
                            collection=collection,
                            source_rank=source_rank,
                            source_line_id=line_id,
                            source=source,
                            source_date=source_date,
                            source_host=_host(source),
                            source_ref=source_ref,
                            text=text,
                            target_surface="__background__",
                            side="background",
                            sense="non_target",
                            domain="diverse_source",
                            matched_terms=(),
                        )
                    )
                continue
            stats["target_token_sentences"] += 1
            collection_stats["target_token_sentences"] += 1
            for surface in observed:
                stats["tokenizer_verified_by_surface"][surface] += 1
            classifications = _classify(text, exact_tokens, config)
            if not classifications:
                stats["unclassified_target_token_rejected"] += 1
                collection_stats["unclassified_target_token_rejected"] += 1
                continue
            if len(classifications) != 1:
                stats["ambiguous_multi_surface_rejected"] += 1
                collection_stats["ambiguous_multi_surface_rejected"] += 1
                continue
            surface, side, sense, domain, matched_terms = classifications[0]
            candidates.append(
                Candidate(
                    collection=collection,
                    source_rank=source_rank,
                    source_line_id=line_id,
                    source=source,
                    source_date=source_date,
                    source_host=_host(source),
                    source_ref=source_ref,
                    text=text,
                    target_surface=surface,
                    side=side,
                    sense=sense,
                    domain=domain,
                    matched_terms=matched_terms,
                )
            )
            collection_stats["classified_candidates"] += 1
        stats["collections"][collection] = dict(collection_stats)

    stats["candidate_before_dedup"] = len(candidates)
    stats["background_reservoir_candidates"] = len(background_candidates)
    stats["tokenizer_verified_by_surface"] = dict(
        sorted(stats["tokenizer_verified_by_surface"].items())
    )
    return candidates + background_candidates, dict(stats)


def deduplicate_candidates(
    candidates: Sequence[Candidate],
    hamming_limit: int,
    min_length_ratio: float,
) -> Tuple[List[Candidate], dict]:
    kept: List[Candidate] = []
    exact_seen: Dict[str, int] = {}
    band_index: MutableMapping[Tuple[int, int], List[int]] = defaultdict(list)
    simhashes: List[int] = []
    normalised: List[str] = []
    exact_rejected = 0
    near_rejected = 0

    for candidate in sorted(candidates, key=lambda item: item.source_order_key):
        norm = _normalise_text(candidate.text)
        digest = hashlib.sha256(norm.encode("utf-8")).hexdigest()
        if digest in exact_seen:
            exact_rejected += 1
            continue
        fingerprint = _simhash64(norm)
        possible: set[int] = set()
        for band in range(4):
            possible.update(band_index[(band, (fingerprint >> (band * 16)) & 0xFFFF)])
        is_near = False
        for index in sorted(possible):
            other = normalised[index]
            ratio = min(len(norm), len(other)) / max(len(norm), len(other), 1)
            if ratio >= min_length_ratio and _hamming(fingerprint, simhashes[index]) <= hamming_limit:
                is_near = True
                break
        if is_near:
            near_rejected += 1
            continue
        index = len(kept)
        kept.append(candidate)
        exact_seen[digest] = index
        simhashes.append(fingerprint)
        normalised.append(norm)
        for band in range(4):
            band_index[(band, (fingerprint >> (band * 16)) & 0xFFFF)].append(index)

    total = len(candidates)
    return kept, {
        "input_candidates": total,
        "kept_candidates": len(kept),
        "exact_duplicates_rejected": exact_rejected,
        "near_duplicates_rejected": near_rejected,
        "dedup_rate": (exact_rejected + near_rejected) / total if total else 0.0,
        "near_duplicate_hamming": hamming_limit,
        "near_duplicate_min_length_ratio": min_length_ratio,
    }


def _bucket_stats(candidates: Iterable[Candidate]) -> dict:
    grouped: MutableMapping[str, List[Candidate]] = defaultdict(list)
    for candidate in candidates:
        grouped[candidate.main_bucket].append(candidate)
    result = {}
    for bucket, rows in sorted(grouped.items()):
        result[bucket] = {
            "verified_occurrences": len(rows),
            "domains": dict(sorted(Counter(row.domain for row in rows).items())),
            "source_hosts": len({row.source_host for row in rows}),
            "source_urls": len({row.source for row in rows if row.source}),
            "collections": dict(sorted(Counter(row.collection for row in rows).items())),
        }
    return result


def make_precheck(
    config: Mapping[str, object],
    collection_stats: Mapping[str, object],
    dedup_stats: Mapping[str, object],
    candidates: Sequence[Candidate],
) -> dict:
    thresholds = config["thresholds"]
    required = thresholds["learning_per_sense"] + thresholds["heldout_per_sense"]
    bucket_stats = _bucket_stats(candidates)
    checks = []
    for surface, surface_config in config["surfaces"].items():
        side_counts = []
        for side in ("a", "b"):
            sense = surface_config[side]["sense"]
            bucket = f"{surface}:{sense}"
            stats = bucket_stats.get(
                bucket,
                {"verified_occurrences": 0, "domains": {}, "source_hosts": 0, "source_urls": 0},
            )
            domain_counts = sorted(stats["domains"].values(), reverse=True)
            checks.extend(
                [
                    {
                        "name": f"{bucket}:capacity",
                        "pass": stats["verified_occurrences"] >= required,
                        "actual": stats["verified_occurrences"],
                        "required": required,
                    },
                    {
                        "name": f"{bucket}:minimum_verified_occurrences",
                        "pass": stats["verified_occurrences"]
                        >= thresholds["minimum_verified_occurrences_per_sense"],
                        "actual": stats["verified_occurrences"],
                        "required": thresholds["minimum_verified_occurrences_per_sense"],
                    },
                    {
                        "name": f"{bucket}:domain_diversity",
                        "pass": len(stats["domains"]) >= thresholds["minimum_domains_per_sense"],
                        "actual": len(stats["domains"]),
                        "required": thresholds["minimum_domains_per_sense"],
                    },
                    {
                        "name": f"{bucket}:second_domain_capacity",
                        "pass": len(domain_counts) >= 2
                        and domain_counts[1] >= thresholds["minimum_second_domain_count"],
                        "actual": domain_counts[1] if len(domain_counts) >= 2 else 0,
                        "required": thresholds["minimum_second_domain_count"],
                    },
                    {
                        "name": f"{bucket}:source_document_diversity",
                        "pass": stats["source_urls"]
                        >= thresholds["minimum_source_documents_per_sense"],
                        "actual": stats["source_urls"],
                        "required": thresholds["minimum_source_documents_per_sense"],
                    },
                    {
                        "name": f"{bucket}:heldout_capacity",
                        "pass": stats["verified_occurrences"] >= thresholds["heldout_per_sense"],
                        "actual": stats["verified_occurrences"],
                        "required": thresholds["heldout_per_sense"],
                    },
                ]
            )
            side_counts.append(min(stats["verified_occurrences"], required))
        ratio = max(side_counts) / min(side_counts) if min(side_counts) else float("inf")
        checks.append(
            {
                "name": f"{surface}:potential_balance_ratio",
                "pass": ratio <= thresholds["maximum_balance_ratio"],
                "actual": ratio,
                "required_max": thresholds["maximum_balance_ratio"],
            }
        )

    checks.append(
        {
            "name": "learning_schema_has_no_lab_fields",
            "pass": not set(SAFE_TEXT_KEYS).intersection(
                {
                    "target_surface",
                    "verification_bucket",
                    "inclusion_reason",
                    "tokenization_verified",
                    "split",
                    "checksum",
                }
            ),
            "actual": list(SAFE_TEXT_KEYS),
        }
    )
    background_stats = bucket_stats.get(
        "__background__:non_target",
        {"verified_occurrences": 0, "source_urls": 0},
    )
    checks.extend(
        [
            {
                "name": "background:capacity",
                "pass": background_stats["verified_occurrences"]
                >= thresholds["background_learning_rows"],
                "actual": background_stats["verified_occurrences"],
                "required": thresholds["background_learning_rows"],
            },
            {
                "name": "background:source_document_diversity",
                "pass": background_stats["source_urls"]
                >= thresholds["minimum_source_documents_per_sense"],
                "actual": background_stats["source_urls"],
                "required": thresholds["minimum_source_documents_per_sense"],
            },
        ]
    )
    return {
        "schema_version": "m6b_crossdomain_artifact_precheck_v1",
        "status": "pass" if all(check["pass"] for check in checks) else "fail",
        "collection_stats": collection_stats,
        "dedup_stats": dedup_stats,
        "bucket_stats": bucket_stats,
        "checks": checks,
    }


def _balanced_select(
    rows: Sequence[Candidate],
    count: int,
    seed: str,
) -> List[Candidate]:
    ranked = sorted(
        rows,
        key=lambda row: (
            _stable_hash(seed, row.main_bucket, row.candidate_key),
            row.source_order_key,
        ),
    )
    remaining = list(ranked)
    selected: List[Candidate] = []
    domain_counts: Counter[str] = Counter()
    host_counts: Counter[str] = Counter()
    while remaining and len(selected) < count:
        best_index = min(
            range(len(remaining)),
            key=lambda index: (
                domain_counts[remaining[index].domain],
                host_counts[remaining[index].source],
                _stable_hash(seed, "pick", remaining[index].candidate_key),
            ),
        )
        chosen = remaining.pop(best_index)
        selected.append(chosen)
        domain_counts[chosen.domain] += 1
        host_counts[chosen.source] += 1
    if len(selected) != count:
        raise RuntimeError(f"selection capacity {len(selected)} < required {count}")
    return selected


def select_rows(config: Mapping[str, object], candidates: Sequence[Candidate]) -> List[Tuple[Candidate, str]]:
    thresholds = config["thresholds"]
    required = thresholds["learning_per_sense"] + thresholds["heldout_per_sense"]
    by_bucket: MutableMapping[str, List[Candidate]] = defaultdict(list)
    for candidate in candidates:
        by_bucket[candidate.main_bucket].append(candidate)

    selected_with_split: List[Tuple[Candidate, str]] = []
    seed = config["seed"]
    for surface, surface_config in config["surfaces"].items():
        for side in ("a", "b"):
            sense = surface_config[side]["sense"]
            bucket = f"{surface}:{sense}"
            selected = _balanced_select(by_bucket[bucket], required, seed)
            heldout_rank = sorted(
                selected,
                key=lambda row: _stable_hash(seed, "heldout", bucket, row.candidate_key),
            )
            heldout_ids = {
                row.candidate_key
                for row in heldout_rank[: thresholds["heldout_per_sense"]]
            }
            selected_with_split.extend(
                (row, "heldout_probe" if row.candidate_key in heldout_ids else "learning")
                for row in selected
            )
    background = _balanced_select(
        by_bucket["__background__:non_target"],
        thresholds["background_learning_rows"],
        f"{seed}:background",
    )
    selected_with_split.extend((row, "learning") for row in background)
    return selected_with_split


def _sentence_id(candidate: Candidate) -> str:
    collection = re.sub(r"[^a-z0-9]+", "_", candidate.collection.lower()).strip("_")
    return f"m6b_xd_{collection}_{candidate.source_line_id:07d}"


def _safe_row(candidate: Candidate) -> dict:
    return {
        "sentence_id": _sentence_id(candidate),
        "text": candidate.text,
        "source_ref": candidate.source_ref,
    }


def _ledger_row(candidate: Candidate, split: str) -> dict:
    sentence_id = _sentence_id(candidate)
    if candidate.target_surface == "__background__":
        reason = (
            "verified_absence_of_configured_target_tokens;"
            f"collection={candidate.collection};source_order={candidate.source_line_id}"
        )
    else:
        reason = (
            f"exact_token={candidate.target_surface};sense={candidate.sense};"
            f"domain={candidate.domain};matched={','.join(candidate.matched_terms)};"
            f"collection={candidate.collection};source_order={candidate.source_line_id}"
        )
    checksum = _stable_hash(
        sentence_id,
        candidate.text,
        candidate.source_ref,
        candidate.target_surface,
        candidate.verification_bucket,
        split,
    )
    return {
        "sentence_id": sentence_id,
        "target_surface": candidate.target_surface,
        "verification_bucket": candidate.verification_bucket,
        "source": candidate.source,
        "inclusion_reason": reason,
        "tokenization_verified": True,
        "split": split,
        "checksum": checksum,
    }


def _round_robin(groups: Sequence[Sequence[Candidate]]) -> List[Candidate]:
    queues = [deque(group) for group in groups]
    output: List[Candidate] = []
    while any(queues):
        for queue in queues:
            if queue:
                output.append(queue.popleft())
    return output


def make_orders(config: Mapping[str, object], learning: Sequence[Candidate]) -> Dict[str, List[Candidate]]:
    background = [row for row in learning if row.target_surface == "__background__"]
    target_learning = [row for row in learning if row.target_surface != "__background__"]
    by_surface_side: MutableMapping[Tuple[str, str], List[Candidate]] = defaultdict(list)
    for candidate in target_learning:
        by_surface_side[(candidate.target_surface, candidate.side)].append(candidate)
    for key in by_surface_side:
        by_surface_side[key].sort(key=lambda row: row.source_order_key)
    surfaces = list(config["surfaces"])
    a_groups = [by_surface_side[(surface, "a")] for surface in surfaces]
    b_groups = [by_surface_side[(surface, "b")] for surface in surfaces]
    interleaved_groups: List[Sequence[Candidate]] = []
    for surface in surfaces:
        interleaved_groups.extend(
            [by_surface_side[(surface, "a")], by_surface_side[(surface, "b")]]
        )
    background_order = sorted(
        background,
        key=lambda row: _stable_hash(config["seed"], "background-order", row.candidate_key),
    )

    def mix(target_rows: Sequence[Candidate]) -> List[Candidate]:
        return _round_robin([list(target_rows), background_order])

    return {
        "a_then_b": mix([row for group in a_groups + b_groups for row in group]),
        "b_then_a": mix([row for group in b_groups + a_groups for row in group]),
        "interleaved": mix(_round_robin(interleaved_groups)),
        "original_source_order": sorted(learning, key=lambda row: row.source_order_key),
    }


def _selected_audit(
    config: Mapping[str, object],
    selected: Sequence[Tuple[Candidate, str]],
    dedup_stats: Mapping[str, object],
) -> dict:
    learning = [row for row, split in selected if split == "learning"]
    heldout = [row for row, split in selected if split == "heldout_probe"]
    buckets = {}
    for bucket in sorted(
        {row.main_bucket for row, _ in selected if row.target_surface != "__background__"}
    ):
        bucket_rows = [(row, split) for row, split in selected if row.main_bucket == bucket]
        buckets[bucket] = {
            "total": len(bucket_rows),
            "learning": sum(split == "learning" for _, split in bucket_rows),
            "heldout_probe": sum(split == "heldout_probe" for _, split in bucket_rows),
            "domains": dict(sorted(Counter(row.domain for row, _ in bucket_rows).items())),
            "source_hosts": len({row.source_host for row, _ in bucket_rows}),
            "source_urls": len({row.source for row, _ in bucket_rows if row.source}),
            "collections": dict(
                sorted(Counter(row.collection for row, _ in bucket_rows).items())
            ),
            "tokenizer_verified_occurrences": sum(
                any(token.text == row.target_surface for token in tokenize(row.text))
                for row, _ in bucket_rows
            ),
        }

    balance = {}
    for surface, surface_config in config["surfaces"].items():
        counts = []
        for side in ("a", "b"):
            bucket = f"{surface}:{surface_config[side]['sense']}"
            counts.append(buckets[bucket]["total"])
        balance[surface] = {
            "side_counts": counts,
            "ratio": max(counts) / min(counts),
        }

    controls = {}
    for name, members in config["cross_surface_controls"].items():
        member_counts = {}
        for member in members:
            count = 0
            for row, _ in selected:
                if row.target_surface != member["surface"] or row.sense != member["sense"]:
                    continue
                if member.get("domain") and row.domain != member["domain"]:
                    continue
                count += 1
            key = ":".join(
                str(member[field])
                for field in ("surface", "sense", "domain")
                if field in member
            )
            member_counts[key] = count
        controls[name] = member_counts

    return {
        "schema_version": "m6b_crossdomain_audit_summary_v1",
        "status": "pass",
        "total_rows": len(selected),
        "learning_rows": len(learning),
        "heldout_probe_rows": len(heldout),
        "background_learning_rows": sum(
            row.target_surface == "__background__" for row in learning
        ),
        "bucket_counts": buckets,
        "balance": balance,
        "cross_surface_controls": controls,
        "dedup": dedup_stats,
        "label_isolation": {
            "safe_text_keys": list(SAFE_TEXT_KEYS),
            "ledger_keys": list(LEDGER_KEYS),
            "learning_contains_verification_bucket": False,
            "learning_contains_split": False,
        },
    }


def build(config_path: Path, output_dir: Path) -> dict:
    config = _read_config(config_path)
    thresholds = config["thresholds"]
    candidates, collection_stats = collect_candidates(config)
    deduped, dedup_stats = deduplicate_candidates(
        candidates,
        hamming_limit=thresholds["near_duplicate_hamming"],
        min_length_ratio=thresholds["near_duplicate_min_length_ratio"],
    )
    precheck = make_precheck(config, collection_stats, dedup_stats, deduped)
    _json_dump(output_dir / "artifact_precheck.json", precheck)
    if precheck["status"] != "pass":
        failed = [check["name"] for check in precheck["checks"] if not check["pass"]]
        raise RuntimeError("artifact-first precheck failed: " + ", ".join(failed))

    selected = select_rows(config, deduped)
    learning = [row for row, split in selected if split == "learning"]
    heldout = [row for row, split in selected if split == "heldout_probe"]
    orders = make_orders(config, learning)

    _json_dump(output_dir / "learning_corpus.json", [_safe_row(row) for row in orders["original_source_order"]])
    _json_dump(output_dir / "heldout_probes.json", [_safe_row(row) for row in heldout])
    for name, rows in orders.items():
        _json_dump(output_dir / "orders" / f"{name}.json", [_safe_row(row) for row in rows])

    ledger_rows = [_ledger_row(row, split) for row, split in selected]
    ledger_rows.sort(key=lambda row: row["sentence_id"])
    ledger_path = output_dir / "lab_ledger.jsonl"
    ledger_path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=False) + "\n" for row in ledger_rows),
        encoding="utf-8",
    )

    collections = []
    for source_config in config["sources"]:
        source_paths = {
            key: _resolve(ROOT, configured_path)
            for key, configured_path in source_config["artifacts"].items()
        }
        collections.append(
            {
                "collection": source_config["collection"],
                "source_url": source_config["source_url"],
                "license_note": source_config["license_note"],
                "segmentation": source_config["segmentation"],
                "artifacts": {
                    key: {
                        "path": str(path.relative_to(ROOT)).replace("\\", "/"),
                        "bytes": path.stat().st_size,
                        "sha256": _sha256_file(path),
                    }
                    for key, path in source_paths.items()
                },
            }
        )
    source_inventory = {
        "schema_version": "m6b_crossdomain_source_inventory_v1",
        "collections": collections,
        "extraction_rule": (
            "scan source order; require exact target token from current tokenizer; "
            "apply pre-registered lab-only sense/domain phrase rules; reject ambiguous; "
            "exact+SimHash near-deduplicate; balance by domain and source document"
        ),
        "original_order_field": "collection config order, then Leipzig sentence id",
    }
    _json_dump(output_dir / "source_inventory.json", source_inventory)

    audit = _selected_audit(config, selected, dedup_stats)
    _json_dump(output_dir / "audit_summary.json", audit)
    manifest = {
        "schema_version": "m6b_crossdomain_manifest_v1",
        "program": "M6B-CROSSDOMAIN-CORPUS-1",
        "design": "specs/M6B_crossdomain_corpus_1_design.md",
        "config": str(config_path.relative_to(ROOT)).replace("\\", "/"),
        "status": "corpus_only_no_signal_integration",
        "source_inventory": "source_inventory.json",
        "artifact_precheck": "artifact_precheck.json",
        "audit_summary": "audit_summary.json",
        "learning_corpus": "learning_corpus.json",
        "heldout_probes": "heldout_probes.json",
        "lab_ledger": "lab_ledger.jsonl",
        "orders": {name: f"orders/{name}.json" for name in orders},
        "row_counts": {
            "total": len(selected),
            "learning": len(learning),
            "heldout_probe": len(heldout),
        },
        "content_checksums": {
            "learning_corpus": _sha256_file(output_dir / "learning_corpus.json"),
            "heldout_probes": _sha256_file(output_dir / "heldout_probes.json"),
            "lab_ledger": _sha256_file(output_dir / "lab_ledger.jsonl"),
            **{
                f"order_{name}": _sha256_file(output_dir / "orders" / f"{name}.json")
                for name in orders
            },
        },
        "red_lines": [
            "real source text only",
            "verification labels stay lab-side",
            "no signal-side integration",
            "no OVERMERGE run",
            "no collapse/regroup implementation",
        ],
    }
    _json_dump(output_dir / "manifest.json", manifest)
    return audit


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    audit = build(args.config.resolve(), args.output.resolve())
    print(
        "PASS M6B-CROSSDOMAIN-CORPUS-1 "
        f"total={audit['total_rows']} learning={audit['learning_rows']} "
        f"heldout={audit['heldout_probe_rows']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
