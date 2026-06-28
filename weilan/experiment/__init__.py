"""Minimal Wiring Experiment: connect kernel dynamics to semantic clusters.

This module bridges the existing kernel (competition-collapse-regroup cycle)
with a simple occurrence-based clustering, testing whether the kernel's
metabolic mechanisms can genuinely manage concept life/death/split.

No new organs — only wiring.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple
import hashlib
import math
import random

from weilan.kernel.carrier import Carrier
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.state import KernelState, KernelStepConfig, KernelStepInput
from weilan.kernel.step import run_kernel_step


# ── 1. Occurrence quantization ──────────────────────────────────────────

@dataclass(frozen=True)
class SemanticOccurrence:
    """One quantized semantic event — the minimal unit kernel can consume."""
    occurrence_id: str
    surface: str                # word form (e.g. "苹果", "bank")
    context_tokens: Tuple[str, ...]  # surrounding tokens (the "flavor")
    source_sentence: str
    frame_index: int


def tokenize_simple(text: str) -> List[str]:
    """Minimal char-level tokenizer for Chinese / word-level for English."""
    # Split on spaces; keep each token as-is for English,
    # or char-split for Chinese runs
    return text.split()


def extract_occurrences(
    sentence: str,
    target_surfaces: Sequence[str],
    frame_index: int,
) -> List[SemanticOccurrence]:
    """Extract occurrences for target surfaces from one sentence."""
    tokens = tokenize_simple(sentence)
    results = []
    for i, token in enumerate(tokens):
        if token in target_surfaces:
            # context = surrounding window (±3 tokens, excluding self)
            start = max(0, i - 3)
            end = min(len(tokens), i + 4)
            context = tuple(t for j, t in enumerate(tokens[start:end]) if j != (i - start))
            oid = hashlib.sha256(
                f"{sentence}:{token}:{i}:{frame_index}".encode()
            ).hexdigest()[:12]
            results.append(SemanticOccurrence(
                occurrence_id=oid,
                surface=token,
                context_tokens=context,
                source_sentence=sentence,
                frame_index=frame_index,
            ))
    return results


# ── 2. Simple context-based clusterer (no embedding) ────────────────────

@dataclass
class SenseCluster:
    """One sense cluster for a surface — grown by context overlap."""
    cluster_id: str
    surface: str
    member_ids: List[str] = field(default_factory=list)
    context_bag: Dict[str, int] = field(default_factory=dict)  # token → count
    source_sentences: List[str] = field(default_factory=list)

    @property
    def size(self) -> int:
        return len(self.member_ids)

    def context_vector_norm(self) -> float:
        return math.sqrt(sum(v * v for v in self.context_bag.values())) or 1e-9

    def similarity(self, context_tokens: Tuple[str, ...]) -> float:
        """Normalized cosine: both sides are L2-normalized frequency vectors."""
        if not self.context_bag or not context_tokens:
            return 0.0
        # Build normalized cluster vector
        cluster_norm = self.context_vector_norm()
        # Build normalized new-context vector (binary bag)
        new_bag: Dict[str, int] = {}
        for t in context_tokens:
            new_bag[t] = new_bag.get(t, 0) + 1
        new_norm = math.sqrt(sum(v * v for v in new_bag.values())) or 1e-9
        # Sparse dot product of normalized vectors
        dot = 0.0
        for token, count in new_bag.items():
            dot += (self.context_bag.get(token, 0) / cluster_norm) * (count / new_norm)
        return dot

    def absorb(self, occurrence: SemanticOccurrence):
        """Add an occurrence to this cluster."""
        self.member_ids.append(occurrence.occurrence_id)
        self.source_sentences.append(occurrence.source_sentence)
        for token in occurrence.context_tokens:
            self.context_bag[token] = self.context_bag.get(token, 0) + 1


class SimpleClusterer:
    """Append-assign by context cosine; open new cluster below threshold."""

    ASSIGN_THRESHOLD = 0.08  # very low: force absorption, only split when context truly disjoint

    def __init__(self):
        self.clusters: Dict[str, List[SenseCluster]] = {}  # surface → clusters
        self._next_id = 0

    def _new_cluster(self, surface: str) -> SenseCluster:
        self._next_id += 1
        cid = f"c{self._next_id:04d}"
        return SenseCluster(cluster_id=cid, surface=surface)

    def assign(self, occ: SemanticOccurrence) -> SenseCluster:
        """Assign occurrence to nearest cluster or open a new one."""
        surface_clusters = self.clusters.setdefault(occ.surface, [])
        best_sim = -1.0
        best_cluster = None
        for cluster in surface_clusters:
            sim = cluster.similarity(occ.context_tokens)
            if sim > best_sim:
                best_sim = sim
                best_cluster = cluster

        if best_cluster and best_sim >= self.ASSIGN_THRESHOLD:
            best_cluster.absorb(occ)
            return best_cluster
        else:
            new = self._new_cluster(occ.surface)
            new.absorb(occ)
            surface_clusters.append(new)
            return new


# ── 3. Cluster → Carrier bridge ────────────────────────────────────────

def clusters_to_carriers(
    surface: str,
    clusters: List[SenseCluster],
) -> Dict[str, Carrier]:
    """Map a surface's clusters to kernel Carriers with conserved q."""
    total_members = sum(c.size for c in clusters)
    if total_members == 0:
        return {}

    budget = ExistenceBudget(total_q=1.0)
    raw_q = {}
    for c in clusters:
        key = f"{surface}#{c.cluster_id}"
        raw_q[key] = float(c.size)

    normalized = budget.normalize(raw_q)
    carriers = {}
    for c in clusters:
        key = f"{surface}#{c.cluster_id}"
        carriers[key] = Carrier(
            carrier_key=key,
            carrier_type="semantic_cluster",
            q=normalized.get(key, 0.0),
            signature=(surface,),
            source_ref=c.cluster_id,
            active=normalized.get(key, 0.0) > 0.0,
        )
    return carriers


# ── 4. Self readout ─────────────────────────────────────────────────────

@dataclass
class SelfSnapshot:
    """One moment's 'self' — read from kernel state, not stored as entity."""
    step_index: int
    dominant: List[Tuple[str, float]]         # (carrier_key, q) top-k
    suppressed: List[str]                      # negative-advantage carriers
    near_collapse: List[Tuple[str, float]]     # (holder_key, oligarch_score)
    recent_collapses: List[str]                # collapsed carrier keys
    lineage_traces: Dict[str, str]             # trace_key → parent_key
    total_carriers: int
    entropy: float

    def summary(self) -> str:
        lines = [f"── Self @ step {self.step_index} ──"]
        lines.append(f"  carriers: {self.total_carriers}, entropy: {self.entropy:.3f}")
        if self.dominant:
            top = self.dominant[0]
            lines.append(f"  dominant: {top[0]} (q={top[1]:.3f})")
        if self.near_collapse:
            lines.append(f"  near-collapse: {self.near_collapse[0]}")
        if self.recent_collapses:
            lines.append(f"  recent collapses: {self.recent_collapses}")
        return "\n".join(lines)


def read_self(
    kernel_state: KernelState,
    top_k: int = 5,
) -> SelfSnapshot:
    """Read 'self' as a projection of current kernel state — not an entity."""
    carriers = kernel_state.carriers
    active = {k: c for k, c in carriers.items() if c.active}

    # Dominant by q
    sorted_by_q = sorted(active.items(), key=lambda x: x[1].q, reverse=True)
    dominant = [(k, c.q) for k, c in sorted_by_q[:top_k]]

    # Entropy
    q_values = [c.q for c in active.values() if c.q > 0]
    entropy = -sum(q * math.log2(q) for q in q_values) if q_values else 0.0

    # Near-collapse: high oligarch score
    near_collapse = []
    if kernel_state.last_authority_readout:
        auth = kernel_state.last_authority_readout
        if hasattr(auth, 'oligarch_readout') and auth.oligarch_readout:
            olr = auth.oligarch_readout
            if olr.oligarch_score > 0.3:
                near_collapse.append((olr.holder_key, olr.oligarch_score))

    # Recent collapses
    recent = [e.collapsed_carrier_key for e in kernel_state.collapse_events[-5:]]

    # Lineage traces
    traces = {}
    for key, ts in kernel_state.trace_states.items():
        traces[key] = getattr(ts, 'parent_carrier_key', '')

    # Suppressed: carriers with q below median
    if len(active) > 2:
        median_q = sorted(c.q for c in active.values())[len(active) // 2]
        suppressed = [k for k, c in active.items() if c.q < median_q * 0.3]
    else:
        suppressed = []

    return SelfSnapshot(
        step_index=kernel_state.step_index,
        dominant=dominant,
        suppressed=suppressed,
        near_collapse=near_collapse,
        recent_collapses=recent,
        lineage_traces=traces,
        total_carriers=len(active),
        entropy=entropy,
    )


# ── 5. Wiring engine ────────────────────────────────────────────────────

@dataclass
class WiringStepRecord:
    """Record of one wiring step for analysis."""
    frame_index: int
    surface: str
    cluster_count: int
    kernel_step_index: int
    collapse_happened: bool
    collapsed_key: str = ""
    regroup_keys: Tuple[str, ...] = ()
    q_conserved: bool = True
    dominant_key: str = ""
    dominant_q: float = 0.0
    entropy: float = 0.0


class MinimalWiringEngine:
    """Connect occurrence stream → clusterer → kernel → readout.

    This is the experiment harness, not a new organ.
    """

    def __init__(self, target_surfaces: Sequence[str], seed: int = 42):
        self.target_surfaces = list(target_surfaces)
        self.clusterer = SimpleClusterer()
        self.kernel_state = KernelState(state_id="minimal_wiring")
        self.config = KernelStepConfig(
            max_transfer_rate=0.08,
            pressure_growth_rate=0.15,
            collapse_release_ratio=1.0,
            regroup_candidate_count=3,
            allow_collapse_apply=True,
        )
        self.history: List[WiringStepRecord] = []
        self._rng = random.Random(seed)

    def feed_sentence(self, sentence: str, frame_index: int) -> List[WiringStepRecord]:
        """Process one sentence through the full wiring pipeline."""
        occurrences = extract_occurrences(sentence, self.target_surfaces, frame_index)
        records = []

        for occ in occurrences:
            # Step 1: assign to cluster (may open new)
            cluster = self.clusterer.assign(occ)

            # Step 2: rebuild carriers for this surface
            surface_clusters = self.clusterer.clusters.get(occ.surface, [])
            new_carriers = clusters_to_carriers(occ.surface, surface_clusters)

            # Step 3: run kernel step with new carrier delta
            step_input = KernelStepInput(
                state=self.kernel_state,
                config=self.config,
                carrier_delta=new_carriers,
            )
            result = run_kernel_step(step_input)
            self.kernel_state = result.post_state

            # Step 4: record
            dominant_key = ""
            dominant_q = 0.0
            if result.post_state.holder_state:
                dominant_key = result.post_state.holder_state.holder_key
                h_carrier = result.post_state.carriers.get(dominant_key)
                dominant_q = h_carrier.q if h_carrier else 0.0

            active = [c for c in result.post_state.carriers.values() if c.active]
            q_vals = [c.q for c in active if c.q > 0]
            entropy = -sum(q * math.log2(q) for q in q_vals) if q_vals else 0.0

            record = WiringStepRecord(
                frame_index=frame_index,
                surface=occ.surface,
                cluster_count=len(surface_clusters),
                kernel_step_index=result.post_state.step_index,
                collapse_happened=result.collapse_event is not None,
                collapsed_key=result.collapse_event.collapsed_carrier_key if result.collapse_event else "",
                regroup_keys=tuple(
                    c.carrier_key for c in result.post_state.carriers.values()
                    if c.active and c.source_ref and result.regroup_event
                ) if result.regroup_event else (),
                q_conserved=result.guard_summary.q_conserved,
                dominant_key=dominant_key,
                dominant_q=dominant_q,
                entropy=entropy,
            )
            records.append(record)
            self.history.append(record)

        return records

    def read_self(self) -> SelfSnapshot:
        """Read current self-projection."""
        return read_self(self.kernel_state)

    def summary(self) -> str:
        """Print experiment summary."""
        lines = ["═══ Minimal Wiring Experiment Summary ═══"]
        total_steps = len(self.history)
        collapses = sum(1 for r in self.history if r.collapse_happened)
        conserved = sum(1 for r in self.history if r.q_conserved)
        lines.append(f"  total steps: {total_steps}")
        lines.append(f"  collapses: {collapses}")
        lines.append(f"  q_conserved: {conserved}/{total_steps}")

        if self.history:
            last = self.history[-1]
            lines.append(f"  final entropy: {last.entropy:.3f}")
            lines.append(f"  final dominant: {last.dominant_key} (q={last.dominant_q:.3f})")

        # Per-surface cluster counts
        for surface in self.target_surfaces:
            clusters = self.clusterer.clusters.get(surface, [])
            lines.append(f"  {surface}: {len(clusters)} clusters, sizes={[c.size for c in clusters]}")

        lines.append("")
        lines.append(self.read_self().summary())
        return "\n".join(lines)
