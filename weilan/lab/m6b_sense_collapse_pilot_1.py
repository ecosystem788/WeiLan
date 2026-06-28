"""M6B-SENSE-COLLAPSE-PILOT-1 — lab-side projection runner (scaffold increment).

Design / pre-registration: ``specs/M6B_sense_collapse_pilot_1_design.md``.

This station does NOT build a collapse organ — the kernel conserved
competition / collapse / regroup loop is already built and contract-faithful
(``weilan/kernel/{existence,cycle,collapse_regroup_path,operators}.py``). This
module is the lab-side *projection runner* that wires sense-formation onto that
loop, per KERNEL-PRINCIPLE-CONTRACT §11/§13:

- kernel stays the authority: q-conservation (``ExistenceBudget``), the collapse
  decision (``CollapseGateDecision`` via the cycle/authority read), and the
  regroup invariants (``apply_kernel_collapse_regroup_path`` enforces
  ``q_conserved / max_q_reduced / effective_count_not_decreased /
  entropy_not_decreased`` + weak trace, raising otherwise);
- the runner owns only the *semantic projection*: sense<->Carrier, the
  per-occurrence q write-back driven by the kernel's advantage readout
  (kernel reads "who should win"; it has no "move q" writer — the runner does
  the write-back and proves conservation via ``ExistenceBudget``), and the
  content-coherent post-bind of regroup candidates.

Scope landed in THIS increment: step-0 source-fact audit, sense->Carrier
projection, one conserved competition step, and the conserved collapse call.
The J1 (re-merge survival) / J2 (self-readout stability) / J3 (deflation double
null) judges, the two baselines, the phase map and the exit-code adjudication
are later increments and are NOT claimed here.

Zero kernel change: this module imports and consumes kernel operators; it never
re-implements competition / collapse / regroup formulas.
"""

from __future__ import annotations

import inspect
import math
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

from weilan.kernel.carrier import Carrier
from weilan.kernel.collapse import CollapseGateDecision
from weilan.kernel.collapse_regroup_path import (
    KernelCollapseRegroupPathConfig,
    KernelCollapseRegroupPathResult,
    apply_kernel_collapse_regroup_path,
)
from weilan.kernel.cycle import (
    KernelCycleInput,
    build_kernel_competition_field,
    read_kernel_holder_state,
    read_kernel_operator_authority,
    run_kernel_cycle_contract,
)
from weilan.kernel.dynamics import HolderState, PressureState
from weilan.kernel.existence import ExistenceBudget
from weilan.kernel.operators import RegroupContractReader

PROGRAM = "M6B-SENSE-COLLAPSE-PILOT-1"

# Pre-registered competition write-back step size (phase-map param; final value
# fixed at freeze). Conservation does not depend on it — the final normalize
# through ExistenceBudget guarantees sum=total_q for any lr in [0, 1].
DEFAULT_COMPETITION_LR = 0.5

SENSE_CARRIER_TYPE = "sense"


class SenseCollapseError(Exception):
    """Raised when a runner-side invariant (e.g. q conservation) does not hold."""


def _with_q(carrier: Carrier, q: float) -> Carrier:
    return Carrier(
        carrier_key=carrier.carrier_key,
        carrier_type=carrier.carrier_type,
        q=q,
        signature=carrier.signature,
        source_ref=carrier.source_ref,
        relations=carrier.relations,
        active=carrier.active,
    )


def project_sense_to_carrier(
    *, surface: str, cluster_id: str, q: float, lineage: Tuple[str, ...]
) -> Carrier:
    """Project one sense cluster into a kernel q-bearing carrier.

    The carrier key namespaces the per-surface arena; ``signature`` carries the
    sense lineage (so VoidGuard sees a difference) and ``source_ref`` the arena
    (so VoidGuard sees a transfer effect). q is the sense's existence share.
    """

    return Carrier(
        carrier_key=f"sense:{surface}:{cluster_id}",
        carrier_type=SENSE_CARRIER_TYPE,
        q=q,
        signature=lineage or (cluster_id,),
        source_ref=f"arena:{surface}",
        active=True,
    )


def conserved_competition_step(
    carriers: Dict[str, Carrier],
    field_matches: Dict[str, float],
    *,
    lr: float = DEFAULT_COMPETITION_LR,
    budget: Optional[ExistenceBudget] = None,
) -> Tuple[Dict[str, Carrier], object, Optional[str]]:
    """One conserved competition step over a surface arena.

    kernel reads the advantage (q_advantage + field_match support + ...);
    the runner moves q toward positive advantage and renormalizes through
    ``ExistenceBudget`` so total q is conserved. field_match enters via the
    kernel's ``CompetitionOperator`` support seam — NOT via a re-implemented
    competition. Raises if conservation is broken.
    """

    budget = budget or ExistenceBudget()
    cycle_input = KernelCycleInput(
        cycle_id="sense_competition", carriers=carriers, existence_budget=budget
    )
    field = build_kernel_competition_field(cycle_input)
    holder = read_kernel_holder_state(field)
    authority = read_kernel_operator_authority(
        carriers=carriers,
        competition_field=field,
        holder_state=holder,
        field_matches=field_matches,
    )
    advantages = {
        key: readout.total_advantage
        for key, readout in authority.competition_readout.advantage_readouts.items()
    }
    current = {key: carrier.q for key, carrier in carriers.items() if carrier.active}
    if not current:
        return dict(carriers), authority, None

    target = budget.normalize(
        {key: max(0.0, current[key] + advantages.get(key, 0.0)) for key in current}
    ) or budget.normalize(current)
    blended = {key: (1.0 - lr) * current[key] + lr * target.get(key, 0.0) for key in current}
    new_q = budget.normalize(blended)
    if not new_q or not budget.check_conserved(new_q):
        raise SenseCollapseError("competition write-back broke q conservation")

    ranked = authority.competition_readout.ranked_carrier_keys
    winner_key = ranked[0] if ranked else None
    next_carriers = {key: _with_q(carriers[key], new_q[key]) for key in new_q}
    return next_carriers, authority, winner_key


def read_collapse_decision(
    carriers: Dict[str, Carrier], *, budget: Optional[ExistenceBudget] = None
) -> Tuple[Optional[HolderState], CollapseGateDecision, object]:
    """Read the kernel collapse decision for the current arena (no apply)."""

    budget = budget or ExistenceBudget()
    cycle_input = KernelCycleInput(
        cycle_id="sense_collapse_read", carriers=carriers, existence_budget=budget
    )
    field = build_kernel_competition_field(cycle_input)
    holder = read_kernel_holder_state(field)
    pressure = (
        PressureState(carrier_key=holder.holder_key, pressure_score=field.pressure_score)
        if holder
        else None
    )
    authority = read_kernel_operator_authority(
        carriers=carriers,
        competition_field=field,
        holder_state=holder,
        pressure_state=pressure,
    )
    return holder, authority.collapse_gate_decision, authority


def maybe_collapse(
    carriers: Dict[str, Carrier],
    *,
    step_index: int = 0,
    budget: Optional[ExistenceBudget] = None,
) -> Optional[KernelCollapseRegroupPathResult]:
    """Apply the kernel collapse/regroup path iff the kernel says collapse_ready.

    Returns the kernel path result (which already conserves q and enforces the
    regroup invariants) or None when the gate is not ready / arena empty.

    NOTE: this generic helper returns the kernel result with ANONYMOUS averaged-q
    regroup candidates UNBOUND — it carries no member information. The
    content-coherent post-bind (mapping candidates to member sub-clusters) lives
    in ``SenseArena._post_bind`` and is exercised by ``SenseArena.collapse_if_ready``
    (the J1 path).
    """

    holder, decision, authority = read_collapse_decision(carriers, budget=budget)
    if holder is None or not decision.collapse_ready:
        return None
    contract = authority.regroup_contract
    return apply_kernel_collapse_regroup_path(step_index, carriers, holder, decision, contract)


# ---------------------------------------------------------------------------
# J1 re-merge survival (mechanism-level, controlled separable vectors)
#
# J1 asks: when the kernel decides an over-merged sense should collapse, do the
# resulting sub-senses SURVIVE free competition, or do they re-merge (collapse
# vacuous)? This increment runs on controlled separable vectors (no embedding
# provider) so a re-merge is the machinery's fault, not the representation's;
# real-embedding J1 is a later increment. Pre-registered J1 params below are
# phase-map knobs (final values fixed at freeze).
# ---------------------------------------------------------------------------

SENSE_Q_FLOOR = 0.05
SENSE_SEPARATION_MAX_COSINE = 0.9
SENSE_ASSIGNMENT_PURITY_MIN = 0.9
J1_FREE_COMPETITION_STEPS = 3
SENSE_RESERVOIR_CAP = 32

Vector = Tuple[float, ...]


def _cosine(a: Sequence[float], b: Sequence[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


def _two_means(vectors: List[Vector], iters: int = 5) -> List[List[int]]:
    """Deterministic 2-means over member vectors (seed = index 0 and the index
    farthest from it). Returns two lists of member indices."""

    n = len(vectors)
    if n == 0:
        return [[], []]
    if n == 1:
        return [[0], []]
    far = max(range(n), key=lambda i: 1.0 - _cosine(vectors[0], vectors[i]))
    c0: List[float] = list(vectors[0])
    c1: List[float] = list(vectors[far])
    groups: List[List[int]] = [[], []]
    dim = len(vectors[0])
    for _ in range(iters):
        groups = [[], []]
        for i, vec in enumerate(vectors):
            (groups[0] if _cosine(vec, c0) >= _cosine(vec, c1) else groups[1]).append(i)
        for slot, members in enumerate(groups):
            if members:
                centroid = [sum(vectors[j][d] for j in members) / len(members) for d in range(dim)]
                if slot == 0:
                    c0 = centroid
                else:
                    c1 = centroid
    return groups


@dataclass
class Sense:
    """A lab-side sense projection: (sum, count) centroid + bounded member
    reservoir + existence share q + weak lineage. NOT a kernel object — it is
    projected to a kernel ``Carrier`` for competition / collapse."""

    sense_id: str
    surface: str
    vector_sum: List[float]
    count: int
    member_refs: List[str]
    member_vectors: List[Vector]
    q: float
    lineage: Tuple[str, ...]
    reservoir_cap: int = SENSE_RESERVOIR_CAP

    def centroid(self) -> Vector:
        denominator = self.count or 1
        return tuple(value / denominator for value in self.vector_sum)

    def absorb(self, ref: str, vec: Vector) -> None:
        if not self.vector_sum:
            self.vector_sum = [0.0] * len(vec)
        self.vector_sum = [s + v for s, v in zip(self.vector_sum, vec)]
        self.count += 1
        if len(self.member_vectors) < self.reservoir_cap:
            self.member_refs.append(ref)
            self.member_vectors.append(tuple(vec))

    def incoherence(self) -> float:
        """Internal mis-fit: mean (1 - cos(member, centroid)), clamped [0,1].
        High when the sense is over-merged (members do not fit one centroid)."""

        if self.count < 2 or not self.member_vectors:
            return 0.0
        centroid = self.centroid()
        scores = [max(0.0, min(1.0, 1.0 - _cosine(m, centroid))) for m in self.member_vectors]
        return sum(scores) / len(scores)


@dataclass
class SenseArena:
    """One per-surface competition arena. Projects its senses to kernel
    carriers, runs the conserved competition step, and drives collapse through
    the kernel path with a content-coherent post-bind."""

    surface: str
    budget: ExistenceBudget = field(default_factory=ExistenceBudget)
    senses: Dict[str, Sense] = field(default_factory=dict)
    reservoir_cap: int = SENSE_RESERVOIR_CAP
    _seq: int = 0
    last_post_bind_degenerate: bool = False

    def new_sid(self) -> str:
        self._seq += 1
        return f"s{self._seq}"

    def _carrier_key(self, sid: str) -> str:
        return f"sense:{self.surface}:{sid}"

    @staticmethod
    def _sid_of(carrier_key: str) -> str:
        return carrier_key.rsplit(":", 1)[1]

    def add_sense(self, sense: Sense) -> None:
        self.senses[sense.sense_id] = sense

    def to_carriers(self) -> Dict[str, Carrier]:
        return {
            self._carrier_key(sid): project_sense_to_carrier(
                surface=self.surface, cluster_id=sid, q=sense.q, lineage=sense.lineage or (sid,)
            )
            for sid, sense in self.senses.items()
        }

    def field_matches(self, vec: Vector) -> Dict[str, float]:
        return {
            self._carrier_key(sid): max(0.0, _cosine(vec, sense.centroid()))
            for sid, sense in self.senses.items()
        }

    def best_sense(self, vec: Vector) -> str:
        return max(self.senses, key=lambda sid: _cosine(vec, self.senses[sid].centroid()))

    def competition_step(self, occ_ref: str, vec: Vector) -> str:
        carriers = self.to_carriers()
        next_carriers, _authority, winner_key = conserved_competition_step(
            carriers, self.field_matches(vec), budget=self.budget
        )
        for carrier_key, carrier in next_carriers.items():
            sid = self._sid_of(carrier_key)
            if sid in self.senses:
                self.senses[sid].q = carrier.q
        # absorb into the SAME winner the kernel ranked for q — keeps the
        # q-competition winner and the member-absorption winner one and the same
        # (no dark seam between them under messy embeddings).
        winner_sid = self._sid_of(winner_key) if winner_key else self.best_sense(vec)
        if winner_sid not in self.senses:
            winner_sid = self.best_sense(vec)
        self.senses[winner_sid].absorb(occ_ref, vec)
        return winner_sid

    def collapse_if_ready(self, step_index: int) -> Optional[KernelCollapseRegroupPathResult]:
        carriers = self.to_carriers()
        cycle_input = KernelCycleInput(
            cycle_id=f"arena:{self.surface}", carriers=carriers, existence_budget=self.budget
        )
        field = build_kernel_competition_field(cycle_input)
        base_holder = read_kernel_holder_state(field)
        if base_holder is None:
            return None
        holder_sid = self._sid_of(base_holder.holder_key)
        holder_sense = self.senses.get(holder_sid)
        if holder_sense is None:
            return None

        # runner feeds honest internal-misfit signals; the KERNEL decides collapse.
        incoherence = holder_sense.incoherence()
        persistence = min(holder_sense.count, 5)
        holder = HolderState(
            holder_key=base_holder.holder_key,
            q=base_holder.q,
            dominance_score=base_holder.dominance_score,
            persistence_steps=persistence,
            suppresses_keys=base_holder.suppresses_keys,
            active=True,
        )
        authority = read_kernel_operator_authority(
            carriers=carriers,
            competition_field=field,
            holder_state=holder,
            pressure_state=PressureState(
                carrier_key=holder.holder_key, pressure_score=incoherence
            ),
            persistence_steps=persistence,
            stagnation_score=incoherence,
        )
        decision = authority.collapse_gate_decision
        if not decision.collapse_ready:
            return None
        result = apply_kernel_collapse_regroup_path(
            step_index,
            carriers,
            holder,
            decision,
            authority.regroup_contract,
            KernelCollapseRegroupPathConfig(regroup_candidate_count=2),
        )
        self._post_bind(holder_sid, result)
        return result

    def _post_bind(self, holder_sid: str, result: KernelCollapseRegroupPathResult) -> None:
        """Bind the kernel's anonymous regroup candidates to content-coherent
        sub-clusters of the collapsed sense's members. kernel owns q/invariants;
        runner owns which occurrences each new sub-sense holds."""

        holder_sense = self.senses.pop(holder_sid)
        for carrier_key, carrier in result.next_carriers.items():
            sid = self._sid_of(carrier_key)
            if sid in self.senses:
                self.senses[sid].q = carrier.q

        trace_key = result.collapse_result.trace_state.trace_key
        candidate_keys = sorted(result.regroup_result.regroup_candidate_keys)[:2]
        groups = _two_means(holder_sense.member_vectors)
        # an empty 2-means child means there was no real 2-way split — flag it so
        # a phantom (centroid-filled, member-less) sub-sense cannot pass as a
        # surviving split.
        self.last_post_bind_degenerate = len(holder_sense.member_vectors) < 2 or any(
            len(groups[slot]) == 0 for slot in range(2)
        )
        dim = len(holder_sense.centroid()) or 1
        for slot, candidate_key in enumerate(candidate_keys):
            indices = groups[slot] if slot < len(groups) else []
            vectors = [holder_sense.member_vectors[j] for j in indices]
            refs = [holder_sense.member_refs[j] for j in indices]
            if not vectors:
                vectors = [holder_sense.centroid()]
                refs = []
            vector_sum = [sum(v[d] for v in vectors) for d in range(dim)]
            candidate_q = (
                result.next_carriers[candidate_key].q if candidate_key in result.next_carriers else 0.0
            )
            # weak, auditable lineage: holder + kernel trace key + candidate key.
            # signature only (VoidGuard difference + audit), never an ongoing force.
            self.add_sense(
                Sense(
                    sense_id=self.new_sid(),
                    surface=self.surface,
                    vector_sum=vector_sum,
                    count=len(vectors),
                    member_refs=list(refs),
                    member_vectors=[tuple(v) for v in vectors],
                    q=candidate_q,
                    lineage=(holder_sid, trace_key, candidate_key),
                    reservoir_cap=self.reservoir_cap,
                )
            )
        renormalized = self.budget.normalize({sid: s.q for sid, s in self.senses.items()})
        for sid, q_value in renormalized.items():
            self.senses[sid].q = q_value


def _assignment_purity(arena: "SenseArena", occurrences: Sequence[Tuple[str, Vector, str]]) -> Tuple[float, bool]:
    """Lab-side scoring only (true labels never enter the signal path): fraction
    of occurrences assigned to their own label's dominant sense, and whether the
    distinct labels map to distinct dominant senses."""

    assigned = {ref: arena.best_sense(vec) for ref, vec, _label in occurrences}
    by_label: Dict[str, List[str]] = defaultdict(list)
    for ref, _vec, label in occurrences:
        by_label[label].append(ref)
    correct = 0
    total = 0
    dominant_by_label: Dict[str, str] = {}
    for label, refs in by_label.items():
        counts = Counter(assigned[ref] for ref in refs)
        dominant, dominant_count = counts.most_common(1)[0]
        dominant_by_label[label] = dominant
        correct += dominant_count
        total += len(refs)
    purity = correct / total if total else 0.0
    distinct = len(set(dominant_by_label.values())) == len(dominant_by_label)
    return purity, distinct


def j1_re_merge_survival(
    occurrences: Sequence[Tuple[str, Vector, str]],
    *,
    surface: str = "x",
    free_steps: int = J1_FREE_COMPETITION_STEPS,
    reservoir_cap: int = SENSE_RESERVOIR_CAP,
) -> Dict[str, object]:
    """Degenerate-start (one over-merged sense) -> kernel collapse -> post-bind
    -> free competition -> measure whether the split survives or re-merges.

    occurrences: (ref, vector, true_label). true_label is lab-side scoring only.
    """

    arena = SenseArena(surface=surface, reservoir_cap=reservoir_cap)
    sid0 = arena.new_sid()
    base = Sense(
        sense_id=sid0,
        surface=surface,
        vector_sum=[],
        count=0,
        member_refs=[],
        member_vectors=[],
        q=1.0,
        lineage=(sid0,),
        reservoir_cap=reservoir_cap,
    )
    arena.add_sense(base)
    for ref, vec, _label in occurrences:
        base.absorb(ref, vec)

    out: Dict[str, object] = {
        "pre_incoherence": round(base.incoherence(), 3),
        "sense_count_start": 1,
    }
    result = arena.collapse_if_ready(0)
    out["collapse_fired"] = result is not None
    if result is None:
        out["survives"] = False
        out["sense_count_after"] = len(arena.senses)
        return out

    order = sorted(occurrences, key=lambda occ: occ[0])
    for _ in range(free_steps):
        for ref, vec, _label in order:
            arena.competition_step(ref, vec)

    senses = list(arena.senses.values())
    survived_q = len(senses) >= 2 and sum(1 for s in senses if s.q > SENSE_Q_FLOOR) >= 2
    centroids = [s.centroid() for s in senses]
    max_pair_cos = 0.0
    for i in range(len(centroids)):
        for j in range(i + 1, len(centroids)):
            max_pair_cos = max(max_pair_cos, _cosine(centroids[i], centroids[j]))
    separated = max_pair_cos < SENSE_SEPARATION_MAX_COSINE
    purity, distinct = _assignment_purity(arena, occurrences)
    degenerate = arena.last_post_bind_degenerate
    survives = (
        survived_q
        and separated
        and distinct
        and purity >= SENSE_ASSIGNMENT_PURITY_MIN
        and not degenerate
    )

    out.update(
        {
            "sense_count_after": len(senses),
            "survived_q": survived_q,
            "separated": separated,
            "distinct_label_senses": distinct,
            "degenerate_split": degenerate,
            "max_pair_cosine": round(max_pair_cos, 3),
            "purity": round(purity, 3),
            "survives": survives,
        }
    )
    return out


# ---------------------------------------------------------------------------
# J3 deflation double-null (mechanism-level): does full (kernel conserved
# competition + collapse) STRICTLY beat a baseline that lacks the surplus?
# baseline-a: append-only nearest-centroid (free-open, no conservation, no
# collapse) — the scaling substrate's essence, given its BEST threshold so the
# comparison is not a strawman. baseline-b (symbolic split / type_carrier) needs
# trajectory signatures and is deferred to real-embedding J3.
#
# ``full_beats_append_only`` is a recorded FINDING, never a pass condition:
# tuning a fixture until full wins would be post-hoc selection and is forbidden.
# ---------------------------------------------------------------------------


@dataclass
class _AppendOnlyCluster:
    vector_sum: List[float]
    count: int

    def centroid(self) -> Vector:
        denominator = self.count or 1
        return tuple(v / denominator for v in self.vector_sum)

    def absorb(self, vec: Vector) -> None:
        self.vector_sum = [s + v for s, v in zip(self.vector_sum, vec)]
        self.count += 1


def _membership_recovery(labels_by_cluster: Dict[str, List[str]], n_true: int) -> Dict[str, object]:
    """Recovery scored on actual cluster MEMBERSHIP (which occurrences a cluster
    holds), not nearest-centroid reassignment: an over-merged cluster that keeps
    both labels is impure and fails, and over-split (too many clusters) fails."""

    nonempty = {cid: labels for cid, labels in labels_by_cluster.items() if labels}
    correct = 0
    total = 0
    by_label: Dict[str, Counter] = defaultdict(Counter)
    for cid, labels in nonempty.items():
        majority = Counter(labels).most_common(1)[0][0]
        correct += sum(1 for label in labels if label == majority)
        total += len(labels)
        for label in labels:
            by_label[label][cid] += 1
    purity = correct / total if total else 0.0
    home = {label: counts.most_common(1)[0][0] for label, counts in by_label.items()}
    distinct = len(set(home.values())) == len(home)
    n_clusters = len(nonempty)
    recovers = bool(
        purity >= SENSE_ASSIGNMENT_PURITY_MIN and distinct and 2 <= n_clusters <= n_true + 1
    )
    return {"purity": round(purity, 3), "distinct": distinct, "n_clusters": n_clusters, "recovers": recovers}


def append_only_recovery(
    occurrences: Sequence[Tuple[str, Vector, str]],
    *,
    thresholds: Sequence[float] = (0.4, 0.5, 0.6, 0.7, 0.8, 0.9),
    n_true: int = 2,
) -> Dict[str, object]:
    """Baseline-a: free-open nearest-centroid append-only clustering (no
    conservation, no collapse), reported at its BEST threshold."""

    best: Dict[str, object] = {"recovers": False, "purity": 0.0, "threshold": None, "n_clusters": 0}
    for threshold in thresholds:
        clusters: Dict[str, _AppendOnlyCluster] = {}
        labels_by_cluster: Dict[str, List[str]] = defaultdict(list)
        seq = 0
        for _ref, vec, label in occurrences:
            if clusters:
                best_cid = max(clusters, key=lambda k: _cosine(vec, clusters[k].centroid()))
                if _cosine(vec, clusters[best_cid].centroid()) >= threshold:
                    clusters[best_cid].absorb(vec)
                    labels_by_cluster[best_cid].append(label)
                    continue
            cid = f"c{seq}"
            seq += 1
            clusters[cid] = _AppendOnlyCluster(list(vec), 1)
            labels_by_cluster[cid].append(label)
        recovery = _membership_recovery(labels_by_cluster, n_true)
        better = (recovery["recovers"] and not best["recovers"]) or (
            not best["recovers"] and recovery["purity"] > best["purity"]
        )
        if better:
            best = {**recovery, "threshold": threshold}
    return best


def j3_deflation_null(
    occurrences: Sequence[Tuple[str, Vector, str]],
    *,
    surface: str = "x",
    n_true: int = 2,
) -> Dict[str, object]:
    """Compare full (kernel collapse) vs append-only baseline on the SAME data.
    The verdict is a finding, not a pass condition (see module note)."""

    full = j1_re_merge_survival(occurrences, surface=surface)
    append_only = append_only_recovery(occurrences, n_true=n_true)
    full_recovers = bool(full.get("survives"))
    append_only_recovers = bool(append_only.get("recovers"))
    full_beats = full_recovers and not append_only_recovers
    return {
        "full_recovers": full_recovers,
        "full_purity": full.get("purity"),
        "append_only_recovers": append_only_recovers,
        "append_only_purity": append_only.get("purity"),
        "append_only_threshold": append_only.get("threshold"),
        "full_beats_append_only": full_beats,
        "verdict": "full_beats_append_only" if full_beats else "deflation_leaning_or_tie",
    }


def step0_audit() -> Dict[str, object]:
    """Re-verify, on the live kernel, the source facts this station rests on.

    The station's whole premise is "the conserved collapse loop is built and
    contract-faithful; we wire to it, we do not build it." This audit fails
    closed if any of those premises does not hold on the current code.
    """

    audit: Dict[str, object] = {"program": PROGRAM, "kernel_imports_present": True}

    budget = ExistenceBudget()
    normalized = budget.normalize({"a": 2.0, "b": 2.0})
    audit["existence_budget_conserves"] = bool(
        normalized and budget.check_conserved(normalized)
    )

    authority_params = inspect.signature(read_kernel_operator_authority).parameters
    cycle_params = inspect.signature(run_kernel_cycle_contract).parameters
    audit["authority_accepts_field_matches"] = "field_matches" in authority_params
    audit["cycle_contract_has_no_field_matches"] = "field_matches" not in cycle_params

    sense_carriers = [
        project_sense_to_carrier(surface="苹果", cluster_id="0", q=0.7, lineage=("hold",)),
        project_sense_to_carrier(surface="苹果", cluster_id="1", q=0.2, lineage=("b",)),
        project_sense_to_carrier(surface="苹果", cluster_id="2", q=0.1, lineage=("c",)),
    ]
    carriers = {carrier.carrier_key: carrier for carrier in sense_carriers}
    holder_key = sense_carriers[0].carrier_key
    holder = HolderState(
        holder_key=holder_key, q=0.7, dominance_score=0.7, persistence_steps=5
    )
    ready = CollapseGateDecision(
        decision_id="audit-ready",
        holder_key=holder_key,
        collapse_ready=True,
        collapse_score=0.9,
    )
    contract = RegroupContractReader().read_contract(ready)
    result = apply_kernel_collapse_regroup_path(0, carriers, holder, ready, contract)
    audit["collapse_apply_q_conserved"] = bool(result.q_conserved)
    audit["collapse_apply_max_q_reduced"] = bool(result.regroup_result.max_q_reduced)
    audit["collapse_apply_entropy_not_decreased"] = bool(
        result.regroup_result.entropy_not_decreased
    )
    trace = result.collapse_result.trace_state
    audit["collapse_emits_weak_trace"] = bool(
        trace.weak_seed_allowed and not trace.direct_holder_allowed
    )

    not_ready = CollapseGateDecision(
        decision_id="audit-not-ready", holder_key=holder_key, collapse_ready=False
    )
    not_ready_contract = RegroupContractReader().read_contract(not_ready)
    try:
        apply_kernel_collapse_regroup_path(0, carriers, holder, not_ready, not_ready_contract)
        audit["collapse_fail_closed_when_not_ready"] = False
    except Exception:
        audit["collapse_fail_closed_when_not_ready"] = True

    try:
        import weilan.language_ingress.type_carrier as type_carrier_mod

        present = hasattr(type_carrier_mod, "detect_split_candidate") and hasattr(
            type_carrier_mod, "ProvisionalTypeCarrier"
        )
        audit["type_carrier_baseline_present"] = present
        audit["type_carrier_path"] = "weilan/language_ingress/type_carrier.py" if present else None
    except Exception:
        audit["type_carrier_baseline_present"] = False
        audit["type_carrier_path"] = None
    audit["baseline_b_mode"] = (
        "reuse_type_carrier" if audit["type_carrier_baseline_present"] else "tiny_lab_baseline"
    )
    return audit


PREMISE_KEYS = (
    "existence_budget_conserves",
    "authority_accepts_field_matches",
    "cycle_contract_has_no_field_matches",
    "collapse_apply_q_conserved",
    "collapse_apply_max_q_reduced",
    "collapse_apply_entropy_not_decreased",
    "collapse_emits_weak_trace",
    "collapse_fail_closed_when_not_ready",
)


__all__ = [
    "DEFAULT_COMPETITION_LR",
    "J1_FREE_COMPETITION_STEPS",
    "PREMISE_KEYS",
    "PROGRAM",
    "SENSE_ASSIGNMENT_PURITY_MIN",
    "SENSE_SEPARATION_MAX_COSINE",
    "Sense",
    "SenseArena",
    "SenseCollapseError",
    "append_only_recovery",
    "conserved_competition_step",
    "j1_re_merge_survival",
    "j3_deflation_null",
    "maybe_collapse",
    "project_sense_to_carrier",
    "read_collapse_decision",
    "step0_audit",
]
