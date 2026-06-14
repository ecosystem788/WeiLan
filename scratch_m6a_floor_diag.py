"""Scratch diagnostic (NOT a committed module): which controlled item drops the
M6a floor 30 -> 29 at 10k, and why.

Mechanism narrowing (verified against weilan/runtime/scheduler.py):
  - In step(), the type-recall ``assignments`` are observational — they are put
    in FrameResult but NEVER passed to run_slot_competition. Only the
    winner-tuple ``supports`` (from the semantic store ``records``) feed the
    competition. So the floor verdict is a function of (rule layer + records),
    NOT of the online type clusters.
  - Therefore the online former, recluster, type-recall and disk I/O are all
    irrelevant to the floor. Skipping them reproduces the SAME records (hence
    the same floor) in a fraction of the time, with embeddings never touched.

This run: reproduce records at 0 / 2k / 5k / 10k real Leipzig sentences (skip
the observational/expensive parts), score all 42 controlled items per-item,
report the flip point, and dump the recall evidence behind any flip.
"""

import sys
import tempfile
from pathlib import Path

import weilan.runtime.scheduler as sched_mod
from weilan.lab.eval_20_8d import evaluate_item, load_items, winners_of
from weilan.lab.m6a_scale_probe import leipzig_stream
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.deposition import recall_eligible
from weilan.runtime.scheduler import FrameStreamScheduler
from weilan.semantic_competition.recurrence import candidate_content_key


def _noop(*args, **kwargs):
    return None


def build_records_state(n_real, provider):
    """Stream the first n_real Leipzig sentences, reproducing the deposition
    store faithfully while skipping everything the floor does not depend on
    (online clustering, type-recall, disk I/O, embeddings)."""

    # Patch disk writes off (state stays in memory; ~53 min of store I/O saved).
    sched_mod.save_store = _noop
    sched_mod.save_stream_state = _noop
    sched_mod.save_type_store = _noop

    work = Path(tempfile.mkdtemp(prefix="m6a_floordiag_"))
    sch = FrameStreamScheduler(work, provider=provider)
    # Skip the observational clustering + type-recall (do NOT touch records).
    sch._ingest_online = _noop
    sch.recluster = _noop
    sch._recall_assignments = lambda *a, **k: ()
    for text in leipzig_stream(n_real):
        sch.step(text)
    return sch


def score_per_item(sch):
    """Cold pass + scored replay pass; return per-item (item, verdict, result)."""

    items = load_items()
    for item in items:  # cold pass
        sch.step(item.text)
    out = []
    for item in items:  # replay pass (scored)
        result = sch.step(item.text)
        verdict = evaluate_item(item, winners_of(result.slot_results))
        out.append((item, verdict, result))
    return out


def floor_count(verdicts):
    correct = sum(1 for _i, v, _r in verdicts if v.scoreable and v.correct)
    scoreable = sum(1 for _i, v, _r in verdicts if v.scoreable)
    return correct, scoreable


def wrong_set(verdicts):
    return {
        i.item_id for i, v, _r in verdicts if v.scoreable and not v.correct
    }


def dump_recall_evidence(sch, item, result):
    """For a flipped item, show which candidate won, and which recall-eligible
    deposited records (real-news pollution) gave winner-tuple support."""

    lines = []
    for slot in result.slot_results:
        winner = next(
            (c for c in slot.candidates if c.candidate_id == slot.final_winner_id),
            None,
        )
        lines.append(
            f"    slot={slot.slot_key} winner_role={slot.final_winner_role}"
            f" flipped={slot.flipped} margin={slot.margin_final:.3f}"
            f" deferred={slot.deferred}"
        )
        # which candidates had a recall-eligible record backing them?
        for cand in slot.candidates:
            if cand.role_type == "unknown_or_defer":
                continue
            rec = sch.records.get(candidate_content_key(cand))
            if rec is not None and recall_eligible(rec):
                srcs = {e.sentence_ref for e in rec.lineage}
                real_src = [s for s in srcs if not s.startswith("s") or True]
                lines.append(
                    f"      RECALL-BACKED cand role={cand.role_type}"
                    f" {cand.source_term}->{cand.target_term}"
                    f" strength={rec.strength:.3f} win_count={rec.win_count}"
                    f" distinct_sources={len(srcs)}"
                )
    return "\n".join(lines)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    provider = default_provider()
    print("provider:", provider.provider_kind)
    if provider.provider_kind.startswith("hash_fallback"):
        print("FAIL: real model unavailable")
        return 1

    scales = [int(x) for x in (sys.argv[1:] or ["0", "2000", "5000", "10000"])]
    per_scale = {}
    for n in scales:
        print(f"\n=== building records @ {n} real sentences ===", flush=True)
        sch = build_records_state(n, provider)
        verdicts = score_per_item(sch)
        c, s = floor_count(verdicts)
        per_scale[n] = (sch, verdicts)
        print(f"  floor @ {n}: {c}/{s}  wrong_items={sorted(wrong_set(verdicts))}")

    # Flip analysis vs the smallest scale (baseline).
    base = scales[0]
    base_wrong = wrong_set(per_scale[base][1])
    print(f"\n=== flips vs baseline @ {base} ===")
    for n in scales[1:]:
        sch, verdicts = per_scale[n]
        now_wrong = wrong_set(verdicts)
        newly_wrong = now_wrong - base_wrong
        recovered = base_wrong - now_wrong
        print(f"\n--- @ {n}: newly_wrong={sorted(newly_wrong)} recovered={sorted(recovered)}")
        vmap = {i.item_id: (i, v, r) for i, v, r in verdicts}
        for item_id in sorted(newly_wrong):
            item, verdict, result = vmap[item_id]
            print(
                f"  FLIPPED {item_id} [{item.validation_group}] '{item.text}'"
                f"\n    expected_role={item.expected_role} got_credited={verdict.credited}"
                f" reason={verdict.reason}"
            )
            print(dump_recall_evidence(sch, item, result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
