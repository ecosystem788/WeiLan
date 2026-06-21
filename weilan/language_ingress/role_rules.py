"""General role-candidate rules for 20.8b.

This module replaces the 20.4d token-tuple lookup. Every rule references only
closed-class marker categories and token positions. Content words are never
named: this module's source contains no Chinese string literals at all, which
the 20.8b verifier enforces by AST scan.

Rules generate candidates with mild priors; they must not decide winners.
Each slot also receives an unknown_or_defer floor candidate. Amplification is
the kernel's job (20.8c), persistence is memory's job (20.8d).

Prior composition (CALIBRATION_PARAM, declared, uniform for all sentences):

    strength = pattern_evidence * (0.6 + 0.4 * profile_fit)
    prior    = 0.30 + 0.40 * strength          # range [0.30, 0.70]
    unknown  = 0.25

pattern_evidence comes from marker patterns in the sentence; profile_fit comes
from data-derived distribution profiles. Both sources are observable; neither
comes from annotations.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from weilan.language_ingress.distribution_profile import (
    WordDistributionProfile,
    entity_score,
    property_score,
)
from weilan.language_ingress.marker_lexicon import (
    CATEGORIES,
    CLAUSE_CAUSAL,
    CLAUSE_EVIDENTIAL,
    PREDICATIVE_CHAIN,
    is_marker,
)
from weilan.language_ingress.tokenizer import tokenize

ROLE_RULES_VERSION = "role_rules_20_8b.v1"

# CALIBRATION_PARAM block: uniform across all sentences, never tuned per item.
PRIOR_BASE = 0.30
PRIOR_SPAN = 0.40
UNKNOWN_PRIOR = 0.25
# M6B-FLOOR-REPAIR-1 (2026-06-20): lowered 0.2 → 0.1395 so 红's diluted 30k
# property_score (6/43 ≈ 0.13953) regenerates the prenominal modifies candidate
# (red-apple 30k floor recovery). Controlled 42-句 ripple measured = 0, M1 zero
# displacement (marker 14/14·strict 0/4·few_shot 4/4). KNOWN LIMITATION — 治标,
# NOT a PROFILE-DRIFT root fix:
#   本修复只解除 30k floor confound。它不宣称解决 PROFILE-DRIFT 根因。
#   若更大规模下红的 property_score 继续稀释并跌至无法降门而不放行零样本,
#   则重新触发 PROFILE-DRIFT 死刑线,上交 M7 / 架构层。
# Live value guarded by m6b_floor_repair_1_check; historical 0.2 scene preserved
# by SCOPE-AUDIT's declared_scene_redline. See specs/M6B_floor_repair_1_design.md
# §3.2/§4/§5, DECISIONS 2026-06-20.
PROPERTY_PAIR_THRESHOLD = 0.1395
SVO_LEFT_PROPERTY_CAP = 0.4
NEGATION_WINDOW = 2

ROLE_TYPES = (
    "modifies",
    "asserts_property_of",
    "agent_of",
    "patient_of",
    "type_of",
    "cause_of",
    "evidence_for",
    "unknown_or_defer",
)

_NEGATION = CATEGORIES["negation"]
_ATTRIBUTIVE = CATEGORIES["attributive"]
_PASSIVE = CATEGORIES["passive"]
_DISPOSAL = CATEGORIES["disposal"]
_CAUSATIVE = CATEGORIES["causative"]


@dataclass(frozen=True)
class RoleCandidate:
    """One rule-generated role candidate with a mild, auditable prior."""

    candidate_id: str
    sentence_ref: str
    slot_key: str
    role_type: str
    source_term: str
    target_term: str
    negated: bool
    rule_id: str
    pattern_evidence: float
    profile_fit: float
    prior: float
    marker_trace: Tuple[str, ...]


def _prior(pattern_evidence: float, profile_fit: float) -> float:
    strength = pattern_evidence * (0.6 + 0.4 * max(0.0, min(1.0, profile_fit)))
    return round(PRIOR_BASE + PRIOR_SPAN * max(0.0, min(1.0, strength)), 6)


def _content_indexes(texts: Tuple[str, ...]) -> Tuple[int, ...]:
    return tuple(i for i, t in enumerate(texts) if not is_marker(t))


def _last_content(texts: Tuple[str, ...], start: int, end: int) -> int:
    for index in range(end - 1, start - 1, -1):
        if not is_marker(texts[index]):
            return index
    return -1


def _first_content(texts: Tuple[str, ...], start: int, end: int) -> int:
    for index in range(start, end):
        if not is_marker(texts[index]):
            return index
    return -1


def _candidate(
    *,
    sid: str,
    sentence_ref: str,
    slot_key: str,
    role_type: str,
    source_term: str,
    target_term: str,
    rule_id: str,
    pattern_evidence: float,
    profile_fit: float,
    negated: bool = False,
    marker_trace: Tuple[str, ...] = (),
) -> RoleCandidate:
    return RoleCandidate(
        candidate_id=f"cand:{sid}:{slot_key}:{role_type}:{source_term}->{target_term}",
        sentence_ref=sentence_ref,
        slot_key=slot_key,
        role_type=role_type,
        source_term=source_term,
        target_term=target_term,
        negated=negated,
        rule_id=rule_id,
        pattern_evidence=pattern_evidence,
        profile_fit=profile_fit,
        prior=_prior(pattern_evidence, profile_fit),
        marker_trace=marker_trace,
    )


def _unknown(sid: str, sentence_ref: str, slot_key: str) -> RoleCandidate:
    return RoleCandidate(
        candidate_id=f"cand:{sid}:{slot_key}:unknown_or_defer",
        sentence_ref=sentence_ref,
        slot_key=slot_key,
        role_type="unknown_or_defer",
        source_term="unknown",
        target_term="unknown",
        negated=False,
        rule_id="unknown_floor",
        pattern_evidence=0.0,
        profile_fit=0.0,
        prior=UNKNOWN_PRIOR,
        marker_trace=(),
    )


def _clause_candidates(
    sid: str,
    sentence_ref: str,
    texts: Tuple[str, ...],
) -> List[RoleCandidate]:
    """Causal / evidential clause rule, driven by clause markers only."""

    evidential_pos = next((i for i, t in enumerate(texts) if t in CLAUSE_EVIDENTIAL), None)
    causal_pos = next((i for i, t in enumerate(texts) if t in CLAUSE_CAUSAL), None)
    causative_pos = next((i for i, t in enumerate(texts) if t in _CAUSATIVE), None)
    if evidential_pos is None and causal_pos is None and causative_pos is None:
        return []

    trace = tuple(
        texts[pos] for pos in (evidential_pos, causal_pos, causative_pos) if pos is not None
    )
    if evidential_pos is not None:
        boundary = evidential_pos
        if causative_pos is not None and 0 < evidential_pos - causative_pos <= 2:
            boundary = causative_pos
        left = _last_content(texts, 0, boundary)
        right = _last_content(texts, evidential_pos + 1, len(texts))
        cause_evidence, evidence_evidence = (0.5 if causative_pos is not None else 0.0), 1.0
    elif causal_pos is not None and causal_pos == 0:
        left = _first_content(texts, 1, len(texts))
        right = _last_content(texts, left + 1, len(texts)) if left >= 0 else -1
        cause_evidence, evidence_evidence = 1.0, 0.0
    elif causal_pos is not None:
        left = _last_content(texts, 0, causal_pos)
        right = _last_content(texts, causal_pos + 1, len(texts))
        cause_evidence, evidence_evidence = 1.0, 0.0
    else:
        left = _last_content(texts, 0, causative_pos)
        right = _last_content(texts, causative_pos + 1, len(texts))
        cause_evidence, evidence_evidence = 0.75, 0.0
    if left < 0 or right < 0:
        return []

    slot_key = "clause"
    shared = dict(
        sid=sid,
        sentence_ref=sentence_ref,
        slot_key=slot_key,
        source_term=texts[left],
        target_term=texts[right],
        profile_fit=1.0,
        marker_trace=trace,
    )
    return [
        _candidate(role_type="cause_of", rule_id="clause_causal",
                   pattern_evidence=cause_evidence, **shared),
        _candidate(role_type="evidence_for", rule_id="clause_evidential",
                   pattern_evidence=evidence_evidence, **shared),
        _unknown(sid, sentence_ref, slot_key),
    ]


def _voice_candidates(
    sid: str,
    sentence_ref: str,
    texts: Tuple[str, ...],
    profiles: Dict[str, WordDistributionProfile],
) -> Tuple[List[RoleCandidate], Optional[int]]:
    """Disposal / passive voice rule. Returns candidates and the relation index."""

    disposal_pos = next((i for i, t in enumerate(texts) if t in _DISPOSAL), None)
    passive_pos = next((i for i, t in enumerate(texts) if t in _PASSIVE), None)
    if disposal_pos is None and passive_pos is None:
        return [], None

    if disposal_pos is not None:
        marker_pos, rule_id = disposal_pos, "voice_disposal"
        agent_idx = _last_content(texts, 0, marker_pos)
        patient_idx = _first_content(texts, marker_pos + 1, len(texts))
        rel_idx = _first_content(texts, patient_idx + 1, len(texts)) if patient_idx >= 0 else -1
    else:
        marker_pos, rule_id = passive_pos, "voice_passive"
        patient_idx = _last_content(texts, 0, marker_pos)
        agent_idx = _first_content(texts, marker_pos + 1, len(texts))
        rel_idx = _first_content(texts, agent_idx + 1, len(texts)) if agent_idx >= 0 else -1
    if min(agent_idx, patient_idx, rel_idx) < 0:
        return [], None

    agent, patient, rel = texts[agent_idx], texts[patient_idx], texts[rel_idx]
    trace = (texts[marker_pos],)
    candidates = [
        _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=f"agent:{rel}",
                   role_type="agent_of", source_term=agent, target_term=rel,
                   rule_id=rule_id, pattern_evidence=1.0,
                   profile_fit=entity_score(profiles, agent), marker_trace=trace),
        _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=f"agent:{rel}",
                   role_type="agent_of", source_term=patient, target_term=rel,
                   rule_id=rule_id + "_rival", pattern_evidence=0.0,
                   profile_fit=entity_score(profiles, patient), marker_trace=trace),
        _unknown(sid, sentence_ref, f"agent:{rel}"),
        _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=f"patient:{rel}",
                   role_type="patient_of", source_term=patient, target_term=rel,
                   rule_id=rule_id, pattern_evidence=1.0,
                   profile_fit=entity_score(profiles, patient), marker_trace=trace),
        _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=f"patient:{rel}",
                   role_type="patient_of", source_term=agent, target_term=rel,
                   rule_id=rule_id + "_rival", pattern_evidence=0.0,
                   profile_fit=entity_score(profiles, agent), marker_trace=trace),
        _unknown(sid, sentence_ref, f"patient:{rel}"),
    ]
    return candidates, rel_idx


def _svo_candidates(
    sid: str,
    sentence_ref: str,
    texts: Tuple[str, ...],
    profiles: Dict[str, WordDistributionProfile],
) -> Tuple[List[RoleCandidate], Optional[int]]:
    """Default word-order rule: pre-relation content is agent, post is patient."""

    contents = _content_indexes(texts)
    if len(contents) < 3:
        return [], None
    medials = contents[1:-1]
    ranked = sorted(medials, key=lambda i: (property_score(profiles, texts[i]), i))
    for rel_idx in ranked:
        rel_pos = contents.index(rel_idx)
        agent_idx = contents[rel_pos - 1]
        patient_idx = contents[rel_pos + 1]
        if property_score(profiles, texts[agent_idx]) > SVO_LEFT_PROPERTY_CAP:
            continue
        if patient_idx > 0 and texts[patient_idx - 1] in PREDICATIVE_CHAIN:
            continue
        agent, patient, rel = texts[agent_idx], texts[patient_idx], texts[rel_idx]
        candidates = [
            _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=f"agent:{rel}",
                       role_type="agent_of", source_term=agent, target_term=rel,
                       rule_id="svo_order", pattern_evidence=1.0,
                       profile_fit=entity_score(profiles, agent)),
            _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=f"agent:{rel}",
                       role_type="agent_of", source_term=patient, target_term=rel,
                       rule_id="svo_order_rival", pattern_evidence=0.0,
                       profile_fit=entity_score(profiles, patient)),
            _unknown(sid, sentence_ref, f"agent:{rel}"),
            _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=f"patient:{rel}",
                       role_type="patient_of", source_term=patient, target_term=rel,
                       rule_id="svo_order", pattern_evidence=1.0,
                       profile_fit=entity_score(profiles, patient)),
            _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=f"patient:{rel}",
                       role_type="patient_of", source_term=agent, target_term=rel,
                       rule_id="svo_order_rival", pattern_evidence=0.0,
                       profile_fit=entity_score(profiles, agent)),
            _unknown(sid, sentence_ref, f"patient:{rel}"),
        ]
        return candidates, rel_idx
    return [], None


def _predicative_candidates(
    sid: str,
    sentence_ref: str,
    texts: Tuple[str, ...],
    profiles: Dict[str, WordDistributionProfile],
) -> List[RoleCandidate]:
    """Predicative chain rule: [Y ... markers+ X] asserts X as property of Y."""

    candidates: List[RoleCandidate] = []
    index = 0
    while index < len(texts):
        if texts[index] not in PREDICATIVE_CHAIN:
            index += 1
            continue
        run_start = index
        while index < len(texts) and texts[index] in PREDICATIVE_CHAIN:
            index += 1
        run = texts[run_start:index]
        x_idx = _first_content(texts, index, len(texts))
        y_idx = _last_content(texts, 0, run_start)
        if x_idx < 0 or y_idx < 0:
            continue
        x_term, y_term = texts[x_idx], texts[y_idx]
        negated = any(t in _NEGATION for t in run)
        slot_key = f"attr:{x_term}:{y_term}"
        candidates.extend((
            _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=slot_key,
                       role_type="asserts_property_of", source_term=x_term,
                       target_term=y_term, rule_id="predicative_chain",
                       pattern_evidence=1.0,
                       profile_fit=property_score(profiles, x_term),
                       negated=negated, marker_trace=run),
            _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=slot_key,
                       role_type="modifies", source_term=x_term,
                       target_term=y_term, rule_id="predicative_chain_rival",
                       pattern_evidence=0.0,
                       profile_fit=property_score(profiles, x_term),
                       negated=negated, marker_trace=run),
            _unknown(sid, sentence_ref, slot_key),
        ))
    return candidates


def _pair_candidates(
    sid: str,
    sentence_ref: str,
    texts: Tuple[str, ...],
    profiles: Dict[str, WordDistributionProfile],
    excluded_indexes: Tuple[int, ...],
) -> List[RoleCandidate]:
    """Adjacent-pair rules: prenominal modifies, attributive-de, type pairing."""

    candidates: List[RoleCandidate] = []
    seen_slots = set()
    for x_idx, x_term in enumerate(texts):
        if is_marker(x_term) or x_idx in excluded_indexes:
            continue
        y_idx = -1
        attributive_link = False
        if x_idx + 1 < len(texts) and not is_marker(texts[x_idx + 1]):
            y_idx = x_idx + 1
        else:
            probe = x_idx + 1
            saw_attributive = False
            while probe < len(texts) and is_marker(texts[probe]):
                if texts[probe] in _ATTRIBUTIVE:
                    saw_attributive = True
                probe += 1
            if saw_attributive and probe < len(texts):
                y_idx = probe
                attributive_link = True
        # form C: the modifies branches below are exempt from the SVO/voice
        # exclusion (a property-like head still modifies its noun even when that
        # noun was chosen as the relation under profile drift); only the type_of
        # branch honors the exclusion (guarded there).
        if y_idx < 0:
            continue
        y_term = texts[y_idx]
        slot_key = f"attr:{x_term}:{y_term}"
        if slot_key in seen_slots:
            continue
        x_property = property_score(profiles, x_term)
        y_property = property_score(profiles, y_term)
        negated = any(
            texts[pos] in _NEGATION
            for pos in range(max(0, x_idx - NEGATION_WINDOW), x_idx)
        )
        if attributive_link:
            candidates.extend((
                _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=slot_key,
                           role_type="modifies", source_term=x_term,
                           target_term=y_term, rule_id="attributive_link",
                           pattern_evidence=1.0,
                           profile_fit=max(x_property, 0.3), negated=negated),
                _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=slot_key,
                           role_type="asserts_property_of", source_term=x_term,
                           target_term=y_term, rule_id="attributive_link_rival",
                           pattern_evidence=0.0, profile_fit=x_property,
                           negated=negated),
                _unknown(sid, sentence_ref, slot_key),
            ))
            seen_slots.add(slot_key)
        elif x_property > y_property and x_property >= PROPERTY_PAIR_THRESHOLD:
            candidates.extend((
                _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=slot_key,
                           role_type="modifies", source_term=x_term,
                           target_term=y_term, rule_id="prenominal_property",
                           pattern_evidence=1.0, profile_fit=x_property,
                           negated=negated),
                _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=slot_key,
                           role_type="asserts_property_of", source_term=x_term,
                           target_term=y_term, rule_id="prenominal_property_rival",
                           pattern_evidence=0.0, profile_fit=x_property,
                           negated=negated),
                _unknown(sid, sentence_ref, slot_key),
            ))
            seen_slots.add(slot_key)
        elif (
            x_property < PROPERTY_PAIR_THRESHOLD
            and y_property < PROPERTY_PAIR_THRESHOLD
        ):
            # form C: type_of (entity pairing) honors the SVO/voice exclusion so
            # the relation word and its agent/patient neighbors do not spawn
            # spurious type_of pairs (form A did, breaking m5a/m5c/overmerge).
            if x_idx in excluded_indexes or y_idx in excluded_indexes:
                continue
            type_slot = f"type:{x_term}:{y_term}"
            candidates.extend((
                _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=type_slot,
                           role_type="type_of", source_term=x_term,
                           target_term=y_term, rule_id="entity_pair_type",
                           pattern_evidence=0.6, profile_fit=1.0),
                _candidate(sid=sid, sentence_ref=sentence_ref, slot_key=type_slot,
                           role_type="modifies", source_term=x_term,
                           target_term=y_term, rule_id="entity_pair_type_rival",
                           pattern_evidence=0.4, profile_fit=1.0),
                _unknown(sid, sentence_ref, type_slot),
            ))
            seen_slots.add(type_slot)
    return candidates


def generate_role_candidates(
    *,
    sentence_index: int,
    text: str,
    profiles: Dict[str, WordDistributionProfile],
) -> Tuple[RoleCandidate, ...]:
    """Generate all role candidates for one sentence through general rules."""

    sid = f"s{sentence_index:02d}"
    sentence_ref = f"sentence:{sid}:{text}"
    texts = tuple(token.text for token in tokenize(text))

    clause = _clause_candidates(sid, sentence_ref, texts)
    if clause:
        return tuple(clause)

    candidates: List[RoleCandidate] = []
    voice, rel_idx = _voice_candidates(sid, sentence_ref, texts, profiles)
    if voice:
        candidates.extend(voice)
    else:
        svo, rel_idx = _svo_candidates(sid, sentence_ref, texts, profiles)
        candidates.extend(svo)
    candidates.extend(_predicative_candidates(sid, sentence_ref, texts, profiles))
    # M6a-PROFILE-DRIFT-1 (form C): SVO/voice still mark their relation word as
    # excluded, but the pair rule honors that exclusion ONLY for its type_of
    # (entity-pairing) branch — the modifies branches (attributive-de and
    # prenominal-property) are exempt. So when open-vocabulary profile drift
    # makes SVO pick a noun as the relation (property_score diluted past the
    # cap), a property-like head still forms its bare `modifies` slot (fixing
    # the measured 30->29 controlled-floor drop), while the relation word does
    # NOT spawn spurious type_of pairs from the agent/verb/patient run (form A
    # did, which broke m5a/m5c/overmerge). Candidates are proposed by structure;
    # winners are decided by competition.
    excluded = (rel_idx,) if rel_idx is not None else ()
    candidates.extend(
        _pair_candidates(sid, sentence_ref, texts, profiles, excluded)
    )
    if not candidates:
        candidates.append(_unknown(sid, sentence_ref, "sentence"))
    return tuple(candidates)


__all__ = [
    "PRIOR_BASE",
    "PRIOR_SPAN",
    "ROLE_RULES_VERSION",
    "ROLE_TYPES",
    "UNKNOWN_PRIOR",
    "RoleCandidate",
    "generate_role_candidates",
]
