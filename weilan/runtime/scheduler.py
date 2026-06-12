"""Frame-stream scheduler v0 (M4a): one sentence, one frame, stores forward.

Each frame: tokenize the sentence (its tokens join the profile base —
the current observation is seen, the future is not), generate role
candidates under prefix profiles, run slot competition under a recurrence
table built strictly from frames 1..n-1 (corroboration means other,
earlier sentences; this frame's strong evidence is admitted only after
its own competition), deposit winners, persist everything. Types are
reclustered every RECLUSTER_INTERVAL frames (absolute frame number) and
at finalize.

All state lives in three store files under one directory — semantic
(deposition records), type (clusters + occurrence contexts) and stream
state (cursor, raw texts, token layers, recurrence sentence-sets). A
scheduler constructed over that directory resumes the life exactly where
it stopped; the M4a verifier holds it to bit-for-bit resume equivalence,
replay determinism and no-future-leakage.

This module sees raw text and its own stores only; annotation fields
never enter.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from weilan.language_ingress.distribution_profile import build_profiles
from weilan.language_ingress.embedding_provider import (
    SentenceEmbeddingProvider,
    default_provider,
)
from weilan.language_ingress.role_rules import generate_role_candidates
from weilan.language_ingress.tokenizer import tokenize
from weilan.memory.deposition import deposit_winners
from weilan.memory.store import (
    load_store,
    load_stream_state,
    save_store,
    save_stream_state,
    save_type_store,
)
from weilan.memory.type_clusters import build_type_clusters
from weilan.semantic_competition.recurrence import (
    STRONG_EVIDENCE_FLOOR,
    candidate_content_key,
)
from weilan.semantic_competition.slot_competition import (
    SlotCompetitionResult,
    run_slot_competition,
)

SCHEDULER_VERSION = "frame_stream_m4a.v1"

# CALIBRATION_PARAM (declared in specs/M4_frame_stream_design.md): types
# are reclustered when the absolute frame number is a multiple of this,
# and always at finalize. Engineering cadence, never tuned per corpus.
RECLUSTER_INTERVAL = 50

SEMANTIC_STORE_NAME = "semantic_store.json"
TYPE_STORE_NAME = "type_store.json"
STREAM_STATE_NAME = "stream_state.json"


@dataclass(frozen=True)
class FrameResult:
    frame_index: int
    sentence_ref: str
    text: str
    slot_results: Tuple[SlotCompetitionResult, ...]
    deposited_records: int
    reclustered: bool


class FrameStreamScheduler:
    """The reborn runtime: walks sentences, deposits structure, persists."""

    def __init__(
        self,
        store_dir: Path,
        provider: Optional[SentenceEmbeddingProvider] = None,
    ) -> None:
        self.store_dir = Path(store_dir)
        self._provider = provider
        cursor, texts, token_layers, recurrence_refs = load_stream_state(
            self.store_dir / STREAM_STATE_NAME
        )
        self.cursor = cursor
        self.texts: List[str] = texts
        self.token_layers: List[Tuple[str, ...]] = token_layers
        self.recurrence_refs: Dict = recurrence_refs
        self.records = load_store(self.store_dir / SEMANTIC_STORE_NAME)

    def provider(self) -> SentenceEmbeddingProvider:
        if self._provider is None:
            self._provider = default_provider()
        return self._provider

    def _recurrence_table(self) -> Dict:
        # +1 keeps recurrence_support's (count - 1) semantics: the support
        # a candidate sees equals the number of EARLIER sentences that
        # produced its tuple — corroboration by the past, never by itself.
        return {key: len(refs) + 1 for key, refs in self.recurrence_refs.items()}

    def step(self, text: str) -> FrameResult:
        index = self.cursor
        tokens = tuple(token.text for token in tokenize(text))
        self.texts.append(text)
        self.token_layers.append(tokens)
        profiles = build_profiles(tuple(self.token_layers))
        candidates = generate_role_candidates(
            sentence_index=index, text=text, profiles=profiles
        )
        table = self._recurrence_table()

        slots: Dict[str, list] = {}
        for candidate in candidates:
            slots.setdefault(candidate.slot_key, []).append(candidate)
        slot_results = tuple(
            run_slot_competition(
                slot_key=slot_key,
                sentence_ref=slot_candidates[0].sentence_ref,
                candidates=tuple(slot_candidates),
                recurrence_table=table,
            )
            for slot_key, slot_candidates in sorted(slots.items())
            if len(slot_candidates) >= 2
        )

        before = len(self.records)
        self.records = deposit_winners(self.records, slot_results)

        for candidate in candidates:
            if candidate.role_type == "unknown_or_defer":
                continue
            if candidate.pattern_evidence < STRONG_EVIDENCE_FLOOR:
                continue
            self.recurrence_refs.setdefault(
                candidate_content_key(candidate), set()
            ).add(candidate.sentence_ref)

        self.cursor += 1
        self._persist()
        reclustered = False
        if self.cursor % RECLUSTER_INTERVAL == 0:
            self.recluster()
            reclustered = True
        return FrameResult(
            frame_index=index,
            sentence_ref=f"s{index:02d}",
            text=text,
            slot_results=slot_results,
            deposited_records=len(self.records) - before,
            reclustered=reclustered,
        )

    def recluster(self) -> None:
        records, relations, by_surface = build_type_clusters(
            tuple(self.texts), self.provider()
        )
        save_type_store(
            records, relations, by_surface, self.store_dir / TYPE_STORE_NAME
        )

    def finalize(self) -> None:
        self.recluster()

    def run(self, texts) -> Tuple[FrameResult, ...]:
        results = tuple(self.step(text) for text in texts)
        self.finalize()
        return results

    def _persist(self) -> None:
        save_store(self.records, self.store_dir / SEMANTIC_STORE_NAME)
        save_stream_state(
            self.cursor,
            self.texts,
            self.token_layers,
            self.recurrence_refs,
            self.store_dir / STREAM_STATE_NAME,
        )


__all__ = [
    "RECLUSTER_INTERVAL",
    "SCHEDULER_VERSION",
    "FrameResult",
    "FrameStreamScheduler",
]
