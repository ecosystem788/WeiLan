"""Multi-step slot competition for 20.8c.

Each slot's role candidates become kernel carriers and run through real
kernel steps under one global configuration. Evidence enters in declared
stages, identical for every sentence:

    steps 1-3  pattern        in-sentence marker evidence only
    steps 4-6  + field        distribution-profile fit
    steps 7-9  + recurrence   bounded cross-sentence corroboration

Every step records the kernel's own AdvantageReadout decomposition, so any
ranking change is attributable to a named term with a data provenance.

Readout rule (declared, uniform): winner is the highest-q carrier after the
final step; the slot defers when the winner is the unknown floor or the
top-2 margin is below MARGIN_FLOOR.

This module receives plain texts and candidates; it never reads corpus
annotations or files.
"""

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.state import KernelState, KernelStepConfig, KernelStepInput
from weilan.kernel.step import run_kernel_step
from weilan.language_ingress.distribution_profile import build_profiles
from weilan.language_ingress.role_rules import RoleCandidate, generate_role_candidates
from weilan.language_ingress.tokenizer import tokenize
from weilan.semantic_competition.recurrence import (
    ContentKey,
    RECURRENCE_CAP,
    build_recurrence_table,
    recurrence_support,
)

SLOT_COMPETITION_VERSION = "slot_competition_20_8c.v1"

# CALIBRATION_PARAM block: one global configuration for every slot of every
# sentence. Tuning happens against aggregate receipts only, never per sample.
STEPS_PER_STAGE = 3
STAGE_NAMES = ("pattern", "pattern+field", "pattern+field+recurrence")
TOTAL_STEPS = STEPS_PER_STAGE * len(STAGE_NAMES)
W_PATTERN = 0.5
W_FIELD = 0.3
MARGIN_FLOOR = 0.03
GLOBAL_STEP_CONFIG = KernelStepConfig(
    allow_collapse_apply=False,
    max_transfer_rate=0.12,
    pressure_growth_rate=0.05,
    fatigue_growth_rate=0.02,
    pressure_decay_rate=0.01,
    fatigue_decay_rate=0.01,
)

ATTRIBUTION_COMPONENTS = (
    "structural_support",
    "field_match",
    "recurrence_support",
    "pressure_relief",
    "q_advantage",
)


@dataclass(frozen=True)
class AdvantageBreakdown:
    """Kernel advantage decomposition for one carrier at one step."""

    q_advantage: float
    structural_support: float
    recurrence_support: float
    field_match: float
    pressure_penalty: float
    total_advantage: float


@dataclass(frozen=True)
class StepRecord:
    step_index: int
    stage: str
    q_map: Tuple[Tuple[str, float], ...]
    breakdowns: Tuple[Tuple[str, AdvantageBreakdown], ...]
    q_conserved: bool


@dataclass(frozen=True)
class SlotCompetitionResult:
    slot_key: str
    sentence_ref: str
    candidates: Tuple[RoleCandidate, ...]
    initial_q: Tuple[Tuple[str, float], ...]
    final_q: Tuple[Tuple[str, float], ...]
    initial_top: str
    final_winner_id: str
    final_winner_role: str
    flipped: bool
    margin_initial: float
    margin_final: float
    deferred: bool
    q_conserved_all_steps: bool
    steps: Tuple[StepRecord, ...]
    attribution: Tuple[Tuple[str, float], ...]


@dataclass(frozen=True)
class SentenceCompetition:
    sentence_index: int
    text: str
    candidates: Tuple[RoleCandidate, ...]
    slot_results: Tuple[SlotCompetitionResult, ...]


@dataclass(frozen=True)
class CorpusCompetitionRun:
    sentences: Tuple[SentenceCompetition, ...]
    recurrence_table: Dict[ContentKey, int]


def _candidate_to_carrier(candidate: RoleCandidate, q: float) -> Carrier:
    return Carrier(
        carrier_key=candidate.candidate_id,
        carrier_type="role_candidate_20_8c",
        q=q,
        signature=(
            candidate.role_type,
            candidate.source_term,
            candidate.target_term,
            str(candidate.negated),
        ),
        source_ref=candidate.sentence_ref,
        relations=(candidate.slot_key,),
        active=True,
    )


def _ranked(q_map: Dict[str, float]) -> Tuple[str, ...]:
    return tuple(key for key, _ in sorted(q_map.items(), key=lambda i: i[1], reverse=True))


def _margin(q_map: Dict[str, float]) -> float:
    values = sorted(q_map.values(), reverse=True)
    return values[0] - values[1] if len(values) > 1 else values[0]


def run_slot_competition(
    *,
    slot_key: str,
    sentence_ref: str,
    candidates: Tuple[RoleCandidate, ...],
    recurrence_table: Dict[ContentKey, int],
    recurrence_cap: float = RECURRENCE_CAP,
    config: KernelStepConfig = GLOBAL_STEP_CONFIG,
    total_steps: int = TOTAL_STEPS,
    extra_stage3_supports: Optional[Dict[str, float]] = None,
) -> SlotCompetitionResult:
    """Run one slot's candidates through staged multi-step kernel competition.

    ``recurrence_cap`` and ``config`` are overridable only for capability
    probes and mutation self-tests; corpus runs use the global defaults.
    ``extra_stage3_supports`` admits additional bounded evidence (e.g. M2
    neighbor votes) into the recurrence stage; callers own its cap.
    """

    initial_q = ExistenceBudget(total_q=1.0).normalize(
        {candidate.candidate_id: candidate.prior for candidate in candidates}
    )
    by_id = {candidate.candidate_id: candidate for candidate in candidates}
    state = KernelState(
        state_id=f"{sentence_ref}:{slot_key}:kernel_state",
        step_index=0,
        carriers={
            cid: _candidate_to_carrier(by_id[cid], q) for cid, q in initial_q.items()
        },
        total_q=1.0,
    )

    structural = {
        c.candidate_id: W_PATTERN * c.pattern_evidence for c in candidates
    }
    field = {c.candidate_id: W_FIELD * c.profile_fit for c in candidates}
    extra = extra_stage3_supports or {}
    recurrence = {
        c.candidate_id: (
            recurrence_support(recurrence_table, c, cap=recurrence_cap)
            + extra.get(c.candidate_id, 0.0)
        )
        for c in candidates
    }

    steps = []
    conserved_flags = []
    steps_per_stage = max(1, total_steps // len(STAGE_NAMES))
    for step_offset in range(total_steps):
        stage_index = min(step_offset // steps_per_stage, len(STAGE_NAMES) - 1)
        result = run_kernel_step(
            KernelStepInput(
                state=state,
                config=config,
                structural_supports=structural,
                field_matches=field if stage_index >= 1 else {},
                recurrence_supports=recurrence if stage_index >= 2 else {},
            )
        )
        readouts = result.authority_readout.competition_readout.advantage_readouts
        breakdowns = tuple(
            (
                key,
                AdvantageBreakdown(
                    q_advantage=readout.q_advantage,
                    structural_support=readout.structural_support,
                    recurrence_support=readout.recurrence_support,
                    field_match=readout.field_match,
                    pressure_penalty=readout.pressure_penalty,
                    total_advantage=readout.total_advantage,
                ),
            )
            for key, readout in sorted(readouts.items())
        )
        q_map = {
            key: carrier.q
            for key, carrier in result.post_state.carriers.items()
            if carrier.active
        }
        steps.append(
            StepRecord(
                step_index=result.post_state.step_index,
                stage=STAGE_NAMES[stage_index],
                q_map=tuple(sorted(q_map.items())),
                breakdowns=breakdowns,
                q_conserved=result.guard_summary.q_conserved,
            )
        )
        conserved_flags.append(result.guard_summary.q_conserved)
        state = result.post_state

    final_q = {
        key: carrier.q for key, carrier in state.carriers.items() if carrier.active
    }
    initial_top = _ranked(initial_q)[0]
    final_ranked = _ranked(final_q)
    final_winner_id = final_ranked[0]
    winner = by_id[final_winner_id]
    flipped = final_winner_id != initial_top
    margin_final = _margin(final_q)
    deferred = winner.role_type == "unknown_or_defer" or margin_final < MARGIN_FLOOR

    # Attribution: cumulative per-component advantage of the winner against
    # the displaced initial top (when flipped) or the runner-up, summed over
    # all steps from the kernel's own readouts.
    rival_id = initial_top if flipped else (
        final_ranked[1] if len(final_ranked) > 1 else final_winner_id
    )
    deltas = {component: 0.0 for component in ATTRIBUTION_COMPONENTS}
    for record in steps:
        breakdown_map = dict(record.breakdowns)
        winner_b = breakdown_map.get(final_winner_id)
        rival_b = breakdown_map.get(rival_id)
        if not winner_b or not rival_b:
            continue
        deltas["structural_support"] += winner_b.structural_support - rival_b.structural_support
        deltas["field_match"] += winner_b.field_match - rival_b.field_match
        deltas["recurrence_support"] += winner_b.recurrence_support - rival_b.recurrence_support
        deltas["pressure_relief"] += rival_b.pressure_penalty - winner_b.pressure_penalty
        deltas["q_advantage"] += winner_b.q_advantage - rival_b.q_advantage
    attribution = tuple(
        sorted(deltas.items(), key=lambda item: item[1], reverse=True)
    )

    return SlotCompetitionResult(
        slot_key=slot_key,
        sentence_ref=sentence_ref,
        candidates=candidates,
        initial_q=tuple(sorted(initial_q.items())),
        final_q=tuple(sorted(final_q.items())),
        initial_top=initial_top,
        final_winner_id=final_winner_id,
        final_winner_role=winner.role_type,
        flipped=flipped,
        margin_initial=_margin(initial_q),
        margin_final=margin_final,
        deferred=deferred,
        q_conserved_all_steps=all(conserved_flags),
        steps=tuple(steps),
        attribution=attribution,
    )


def run_corpus_competitions(texts: Tuple[str, ...]) -> CorpusCompetitionRun:
    """Run all slot competitions for a list of plain sentence texts."""

    token_layers = tuple(
        tuple(token.text for token in tokenize(text)) for text in texts
    )
    profiles = build_profiles(token_layers)
    per_sentence_candidates = tuple(
        generate_role_candidates(sentence_index=index, text=text, profiles=profiles)
        for index, text in enumerate(texts)
    )
    recurrence_table = build_recurrence_table(per_sentence_candidates)

    sentences = []
    for index, text in enumerate(texts):
        candidates = per_sentence_candidates[index]
        slots: Dict[str, list] = {}
        for candidate in candidates:
            slots.setdefault(candidate.slot_key, []).append(candidate)
        slot_results = tuple(
            run_slot_competition(
                slot_key=slot_key,
                sentence_ref=slot_candidates[0].sentence_ref,
                candidates=tuple(slot_candidates),
                recurrence_table=recurrence_table,
            )
            for slot_key, slot_candidates in sorted(slots.items())
            if len(slot_candidates) >= 2
        )
        sentences.append(
            SentenceCompetition(
                sentence_index=index,
                text=text,
                candidates=candidates,
                slot_results=slot_results,
            )
        )
    return CorpusCompetitionRun(
        sentences=tuple(sentences),
        recurrence_table=recurrence_table,
    )


__all__ = [
    "ATTRIBUTION_COMPONENTS",
    "AdvantageBreakdown",
    "CorpusCompetitionRun",
    "GLOBAL_STEP_CONFIG",
    "MARGIN_FLOOR",
    "STAGE_NAMES",
    "STEPS_PER_STAGE",
    "SLOT_COMPETITION_VERSION",
    "SentenceCompetition",
    "SlotCompetitionResult",
    "StepRecord",
    "TOTAL_STEPS",
    "W_FIELD",
    "W_PATTERN",
    "run_corpus_competitions",
    "run_slot_competition",
]
