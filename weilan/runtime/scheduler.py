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

from weilan.language_ingress.distribution_profile import (
    WordDistributionProfile,
    build_profiles,
)
from weilan.language_ingress.marker_lexicon import (
    NOMINAL_INTRO,
    PREDICATIVE_CHAIN,
    is_marker,
)
from weilan.language_ingress.embedding_provider import (
    SentenceEmbeddingProvider,
    default_provider,
)
from weilan.language_ingress.role_rules import generate_role_candidates
from weilan.language_ingress.tokenizer import tokenize
from weilan.memory.deposition import (
    deposit_winners,
    distinct_source_count,
    recall_eligible,
)
from weilan.memory.store import (
    iter_stream_frames,
    lineage_source_count,
    load_stream_cursor_recurrence,
    load_stream_cursor,
    load_stream_frame,
    load_store,
    load_stream_state,
    load_type_store,
    recurrence_count,
    save_store,
    save_stream_state,
    save_type_store,
)
import weilan.memory.storage_backend as storage_backend
from weilan.memory.online_type import OnlineTypeFormer
from weilan.memory.type_clusters import INSTANCE_OF_RELATION_TYPE, TypeOccurrence
from weilan.memory.working_frame import (
    RecallAssignment,
    TypeRecallIndex,
    WinnerRecallIndex,
    build_working_frame,
)
from weilan.wir.relation import WirRelation
from weilan.semantic_competition.recurrence import (
    SATURATION_COUNT,
    STRONG_EVIDENCE_FLOOR,
    candidate_content_key,
)
from weilan.semantic_competition.slot_competition import (
    SlotCompetitionResult,
    run_slot_competition,
)

SCHEDULER_VERSION = "frame_stream_m4b.v1"

# CALIBRATION_PARAM (declared in specs/M4_frame_stream_design.md): types
# are reclustered when the absolute frame number is a multiple of this,
# and always at finalize. Engineering cadence, never tuned per corpus.
RECLUSTER_INTERVAL = 50

# CALIBRATION_PARAM (M4b declaration): bounded support a recall-eligible
# deposition record may inject into the recurrence stage — aligned with
# RECURRENCE_CAP (no new magnitude). Memory is evidence, never authority.
RECALL_SUPPORT_CAP = 0.15

# CALIBRATION_PARAM (M4d declaration, contract amendment recorded in the
# M4 spec): stores are flushed every PERSIST_INTERVAL frames, at every
# recluster, and at finalize/flush. Crash recovery = cold start from the
# latest checkpoint + deterministically re-living at most K-1 frames;
# the final state is bit-identical (frame steps are pure functions of
# prior state).
PERSIST_INTERVAL = 10
ACTIVE_WINDOW_FRAMES = PERSIST_INTERVAL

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
    assignments: Tuple[RecallAssignment, ...] = ()
    recall_supports: Tuple[Tuple[str, float], ...] = ()


class FrameStreamScheduler:
    """The reborn runtime: walks sentences, deposits structure, persists."""

    def __init__(
        self,
        store_dir: Path,
        provider: Optional[SentenceEmbeddingProvider] = None,
        recall_supports_enabled: bool = True,
        active_window_frames: Optional[int] = None,
        recurrence_externalized: bool = False,
        recall_index_enabled: bool = True,
        recall_use_member_avg: bool = False,
    ) -> None:
        # ``recall_supports_enabled`` is an exam/mutation seam (like the
        # recurrence_cap override in run_slot_competition): real streams
        # always run with recall on.
        self.store_dir = Path(store_dir)
        self._provider = provider
        self.recall_supports_enabled = recall_supports_enabled
        self.active_window_frames = active_window_frames
        self.recurrence_externalized = recurrence_externalized
        self.recall_index_enabled = recall_index_enabled
        # WALL-2c-adopt: main recall scores against the persisted centroid (V1)
        # by default; this seam (True) forces the exact member-avg path for the
        # adopt equivalence check and for any future re-review.
        self.recall_use_member_avg = recall_use_member_avg
        self._active_window_enabled = active_window_frames is not None
        if self.recurrence_externalized and storage_backend.get_backend().kind != "sqlite":
            raise ValueError("recurrence externalization is only supported by sqlite backend")
        if self._active_window_enabled:
            if storage_backend.get_backend().kind != "sqlite":
                raise ValueError("active window is only supported by sqlite backend")
            if active_window_frames <= 0:
                raise ValueError("active_window_frames must be positive")
            if self.recurrence_externalized:
                cursor = load_stream_cursor(self.store_dir / STREAM_STATE_NAME)
                recurrence_refs = {}
            else:
                cursor, recurrence_refs = load_stream_cursor_recurrence(
                    self.store_dir / STREAM_STATE_NAME
                )
            self.cursor = cursor
            self.window_start = max(0, cursor - active_window_frames)
            self.texts: List[str] = []
            self.token_layers: List[Tuple[str, ...]] = []
        else:
            if self.recurrence_externalized:
                cursor = load_stream_cursor(self.store_dir / STREAM_STATE_NAME)
                frames = tuple(iter_stream_frames(self.store_dir / STREAM_STATE_NAME))
                texts = [text for _idx, text, _tokens in frames]
                token_layers = [tokens for _idx, _text, tokens in frames]
                recurrence_refs = {}
            else:
                cursor, texts, token_layers, recurrence_refs = load_stream_state(
                    self.store_dir / STREAM_STATE_NAME
                )
            self.cursor = cursor
            self.window_start = 0
            self.texts: List[str] = texts
            self.token_layers: List[Tuple[str, ...]] = token_layers
        self.recurrence_refs: Dict = recurrence_refs
        self._pending_recurrence_refs: Dict = self.recurrence_refs if self.recurrence_externalized else {}
        self.records = load_store(self.store_dir / SEMANTIC_STORE_NAME)
        self.type_records, _, self.member_occurrences = load_type_store(
            self.store_dir / TYPE_STORE_NAME
        )
        self._type_recall_index = TypeRecallIndex(self.type_records)
        self._winner_recall_index = WinnerRecallIndex(self.records)
        # M4d incremental profiles: additive counters mirroring
        # build_profiles exactly; rebuilt once from persisted layers on
        # cold start, then advanced per frame. The profile dict is updated
        # only for words touched by the current frame.
        self._occurrence: Dict[str, int] = {}
        self._after_predicative: Dict[str, int] = {}
        self._after_nominal: Dict[str, int] = {}
        self._profiles: Dict[str, WordDistributionProfile] = {}
        if self._active_window_enabled:
            for idx, text, layer in iter_stream_frames(self.store_dir / STREAM_STATE_NAME):
                self._advance_profiles(layer)
                if idx >= self.window_start:
                    self.texts.append(text)
                    self.token_layers.append(layer)
        else:
            for layer in self.token_layers:
                self._advance_profiles(layer)
        # TYPE-FORMATION-ONLINE-ADOPT: type formation is now online — each
        # frame's occurrences are ingested into a streaming former (near
        # linear), replacing the O(k^2-k^3) batch recluster. The former is
        # NOT serialized (its float centroids are huge and re-encoding them
        # each checkpoint dominated runtime); like the profiles above, it is
        # rebuilt deterministically from the persisted texts on cold start,
        # so resume stays bit-for-bit. recluster() degrades to a snapshot of
        # records into the type_store the recall path reads.
        self._dirty_surfaces = set()
        self._online = OnlineTypeFormer(self.provider())
        if self._active_window_enabled:
            for layer_index, text, layer in iter_stream_frames(self.store_dir / STREAM_STATE_NAME):
                self._ingest_online(layer_index, text, layer)
        else:
            for layer_index, layer in enumerate(self.token_layers):
                self._ingest_online(layer_index, self.texts[layer_index], layer)
        self._dirty_semantic_keys = set()
        self._dirty_frame_indices = set()
        self._dirty_recurrence_refs = set()
        self._dirty_frame_rows = {}

    def _advance_profiles(self, tokens) -> None:
        touched = set()
        for position, word in enumerate(tokens):
            if is_marker(word):
                continue
            self._occurrence[word] = self._occurrence.get(word, 0) + 1
            touched.add(word)
            if position == 0:
                continue
            previous = tokens[position - 1]
            if previous in PREDICATIVE_CHAIN:
                self._after_predicative[word] = (
                    self._after_predicative.get(word, 0) + 1
                )
            if previous in NOMINAL_INTRO:
                self._after_nominal[word] = self._after_nominal.get(word, 0) + 1
        for word in touched:
            self._profiles[word] = WordDistributionProfile(
                word=word,
                occurrence_count=self._occurrence[word],
                after_predicative_count=self._after_predicative.get(word, 0),
                after_nominal_intro_count=self._after_nominal.get(word, 0),
            )

    def _window_local_index(self, global_idx: int) -> Optional[int]:
        local_idx = int(global_idx) - self.window_start
        if 0 <= local_idx < len(self.texts):
            return local_idx
        return None

    def _frame_text(self, global_idx: int) -> str:
        local_idx = self._window_local_index(global_idx)
        if local_idx is not None:
            return self.texts[local_idx]
        if not self._active_window_enabled:
            return self.texts[global_idx]
        return load_stream_frame(self.store_dir / STREAM_STATE_NAME, global_idx)[1]

    def _frame_tokens(self, global_idx: int) -> Tuple[str, ...]:
        local_idx = self._window_local_index(global_idx)
        if local_idx is not None:
            return self.token_layers[local_idx]
        if not self._active_window_enabled:
            return self.token_layers[global_idx]
        return load_stream_frame(self.store_dir / STREAM_STATE_NAME, global_idx)[2]

    def _trim_active_window(self) -> None:
        if not self._active_window_enabled:
            return
        while len(self.texts) > self.active_window_frames:
            self.texts.pop(0)
            self.token_layers.pop(0)
            self.window_start += 1

    def provider(self) -> SentenceEmbeddingProvider:
        if self._provider is None:
            self._provider = default_provider()
        return self._provider

    def _candidate_keys(self, candidates) -> set:
        return {
            candidate_content_key(candidate)
            for candidate in candidates
            if candidate.role_type != "unknown_or_defer"
        }

    def _recurrence_table(self, candidates) -> Dict:
        # +1 keeps recurrence_support's (count - 1) semantics: the support
        # a candidate sees equals the number of EARLIER sentences that
        # produced its tuple — corroboration by the past, never by itself.
        table = {}
        for key in sorted(self._candidate_keys(candidates)):
            if self.recurrence_externalized:
                count = recurrence_count(self.store_dir / STREAM_STATE_NAME, key)
                count += len(self._pending_recurrence_refs.get(key, set()))
            else:
                count = len(self.recurrence_refs.get(key, set()))
            if count:
                table[key] = count + 1
        return table

    def _recall_supports(self, candidates) -> Dict[str, float]:
        """Winner-tuple recall channel (M4b): a candidate whose content
        tuple matches a recall-eligible deposition record gets bounded
        support — persistent memory speaking into the recurrence stage."""

        if not self.recall_supports_enabled:
            return {}
        supports: Dict[str, float] = {}
        for candidate in candidates:
            if candidate.role_type == "unknown_or_defer":
                continue
            record = self.records.get(candidate_content_key(candidate))
            if record is None:
                continue
            source_count = distinct_source_count(record)
            if self.recurrence_externalized:
                persisted_count = lineage_source_count(
                    self.store_dir / SEMANTIC_STORE_NAME,
                    record.content_key,
                )
                source_count = max(source_count, persisted_count)
            if source_count < 2:
                continue
            scale = min(
                1.0,
                (source_count - 1) / (SATURATION_COUNT - 1),
            )
            if scale > 0.0:
                supports[candidate.candidate_id] = round(
                    RECALL_SUPPORT_CAP * scale, 6
                )
        return supports

    def _recall_assignments(
        self, text: str, frame_ref: str
    ) -> Tuple[RecallAssignment, ...]:
        """Type-recall channel (M4b): the working frame's view of this
        sentence under the CURRENT type store — same sentence, different
        history, different assignment. Skipped while the type store is
        empty (no embeddings needed before the first recluster)."""

        if not self.type_records:
            return ()
        frame = build_working_frame(
            text,
            frame_ref,
            self.type_records,
            self.member_occurrences,
            self.records,
            self.provider(),
            type_index=(
                self._type_recall_index if self.recall_index_enabled else None
            ),
            winner_index=(
                self._winner_recall_index if self.recall_index_enabled else None
            ),
            recall_use_member_avg=self.recall_use_member_avg,
        )
        return frame.assignments

    def _semantic_dirty_from_slots(self, slot_results) -> set:
        dirty = set()
        for result in slot_results:
            if result.deferred:
                continue
            winner = next(
                c for c in result.candidates if c.candidate_id == result.final_winner_id
            )
            if winner.role_type == "unknown_or_defer":
                continue
            dirty.add(candidate_content_key(winner))
        return dirty

    def step(self, text: str) -> FrameResult:
        index = self.cursor
        tokens = tuple(token.text for token in tokenize(text))
        self.texts.append(text)
        self.token_layers.append(tokens)
        self._dirty_frame_indices.add(index)
        self._dirty_frame_rows[index] = (text, tokens)
        self._advance_profiles(tokens)
        candidates = generate_role_candidates(
            sentence_index=index, text=text, profiles=self._profiles
        )
        table = self._recurrence_table(candidates)
        assignments = self._recall_assignments(text, f"f{index:02d}")
        supports = self._recall_supports(candidates)

        slots: Dict[str, list] = {}
        for candidate in candidates:
            slots.setdefault(candidate.slot_key, []).append(candidate)
        slot_results = tuple(
            run_slot_competition(
                slot_key=slot_key,
                sentence_ref=slot_candidates[0].sentence_ref,
                candidates=tuple(slot_candidates),
                recurrence_table=table,
                extra_stage3_supports=supports or None,
            )
            for slot_key, slot_candidates in sorted(slots.items())
            if len(slot_candidates) >= 2
        )

        before = len(self.records)
        semantic_dirty = self._semantic_dirty_from_slots(slot_results)
        self._dirty_semantic_keys.update(semantic_dirty)
        self.records = deposit_winners(self.records, slot_results)
        if self.recall_index_enabled:
            for key in semantic_dirty:
                record = self.records.get(key)
                if record is not None:
                    self._winner_recall_index.upsert(key, record)

        for candidate in candidates:
            if candidate.role_type == "unknown_or_defer":
                continue
            if candidate.pattern_evidence < STRONG_EVIDENCE_FLOOR:
                continue
            key = candidate_content_key(candidate)
            if self.recurrence_externalized:
                refs = self._pending_recurrence_refs.setdefault(key, set())
            else:
                refs = self.recurrence_refs.setdefault(key, set())
            before_ref_count = len(refs)
            refs.add(candidate.sentence_ref)
            if len(refs) != before_ref_count:
                self._dirty_recurrence_refs.add((key, candidate.sentence_ref))

        self._ingest_online(index, text, tokens)

        self.cursor += 1
        self._trim_active_window()
        if self.cursor % PERSIST_INTERVAL == 0:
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
            assignments=assignments,
            recall_supports=tuple(sorted(supports.items())),
        )

    def _ingest_online(self, index: int, text: str, tokens: Tuple[str, ...]) -> None:
        """ONLINE-ADOPT: feed this frame's occurrences into the online former.
        Refs/context mirror collect_surface_occurrences exactly so the online
        store stays comparable to the batch oracle."""

        for surface in sorted(set(tokens)):
            if is_marker(surface):
                continue
            context = tuple(t for t in tokens if t != surface and not is_marker(t))
            self._online.ingest(
                TypeOccurrence(
                    occurrence_ref=f"occ:s{index:02d}:{surface}",
                    surface=surface,
                    sentence_index=index,
                    sentence_text=text,
                    context_tokens=context,
                )
            )
            if surface in self._online.clusters:
                self._dirty_surfaces.add(surface)

    def recluster(self) -> None:
        # ONLINE-ADOPT: no batch recompute — snapshot the online former's
        # records to the type_store the recall path reads. Member
        # occurrences (text + context) and instance_of relations are
        # rebuilt from the former's clusters (linear), not re-clustered.
        records = self._online.records()
        by_surface: Dict[str, list] = {}
        relations = []
        mean_by_id = {r.type_id: r.mean_internal_similarity for r in records}
        index_by_first_ref = {r.member_refs[0]: r.type_id for r in records}
        for surface in sorted(self._online.clusters):
            for cluster in self._online.clusters[surface]:
                type_id = index_by_first_ref.get(cluster.member_refs[0])
                strength = mean_by_id.get(type_id, 1.0)
                for ref, ctx in zip(cluster.member_refs, cluster.member_contexts):
                    i = int(ref.split(":")[1][1:])
                    occurrence = self.member_occurrences.get(ref)
                    if occurrence is None:
                        occurrence = TypeOccurrence(
                            occurrence_ref=ref,
                            surface=surface,
                            sentence_index=i,
                            sentence_text=self._frame_text(i),
                            context_tokens=ctx,
                        )
                    by_surface.setdefault(surface, []).append(occurrence)
                    relations.append(
                        WirRelation(
                            relation_id=f"rel:instance_of:{ref}:{type_id}",
                            relation_type=INSTANCE_OF_RELATION_TYPE,
                            source_object_id=ref,
                            target_object_id=type_id,
                            strength=strength,
                            evidence=(f"online_member_of={type_id}", "provisional"),
                        )
                    )
        dirty_surfaces = set(self._dirty_surfaces)
        save_type_store(
            records, tuple(relations), by_surface,
            self.store_dir / TYPE_STORE_NAME,
            dirty=dirty_surfaces,
        )
        self._dirty_surfaces.difference_update(dirty_surfaces)
        self.type_records = records
        self.member_occurrences = {
            occurrence.occurrence_ref: occurrence
            for members in by_surface.values()
            for occurrence in members
        }
        self._type_recall_index = TypeRecallIndex(self.type_records)

    def flush(self) -> None:
        """Force a checkpoint (harness/clean-shutdown seam)."""

        self._persist()

    def finalize(self) -> None:
        self.flush()
        self.recluster()

    def run(self, texts) -> Tuple[FrameResult, ...]:
        results = tuple(self.step(text) for text in texts)
        self.finalize()
        return results

    def _persist(self) -> None:
        semantic_dirty = {"semantic_keys": set(self._dirty_semantic_keys)}
        stream_dirty = {
            "frame_indices": set(self._dirty_frame_indices),
            "recurrence_refs": set(self._dirty_recurrence_refs),
        }
        if self._active_window_enabled:
            stream_dirty["active_window"] = True
            stream_dirty["frame_rows"] = dict(self._dirty_frame_rows)
        save_store(
            self.records,
            self.store_dir / SEMANTIC_STORE_NAME,
            dirty=semantic_dirty,
        )
        save_stream_state(
            self.cursor,
            self.texts,
            self.token_layers,
            self.recurrence_refs,
            self.store_dir / STREAM_STATE_NAME,
            dirty=stream_dirty,
        )
        self._dirty_semantic_keys.clear()
        self._dirty_frame_indices.clear()
        self._dirty_recurrence_refs.clear()
        self._dirty_frame_rows.clear()
        if self.recurrence_externalized:
            self._pending_recurrence_refs.clear()


__all__ = [
    "PERSIST_INTERVAL",
    "ACTIVE_WINDOW_FRAMES",
    "RECALL_SUPPORT_CAP",
    "RECLUSTER_INTERVAL",
    "SCHEDULER_VERSION",
    "FrameResult",
    "FrameStreamScheduler",
]
