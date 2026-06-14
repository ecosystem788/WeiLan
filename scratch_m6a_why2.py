"""Decisive ablation: WHY does attr_mod_001 '红苹果放在桌上' flip at 5k?

Disentangle the three evidence channels by dumping, at 0-real vs 5k-real, for
each slot of the item: every candidate's role, structural pattern_evidence,
profile_fit (the distribution-profile channel), the recall support it receives
(winner-tuple channel), the recurrence-table count, and initial/final q. The
component that changes between 0 and 5k is the cause.
"""

import sys
import tempfile
from pathlib import Path

import weilan.runtime.scheduler as sched_mod
from weilan.lab.eval_20_8d import evaluate_item, load_items, winners_of
from weilan.lab.m6a_scale_probe import leipzig_stream
from weilan.language_ingress.embedding_provider import default_provider
from weilan.runtime.scheduler import FrameStreamScheduler
from weilan.semantic_competition.recurrence import candidate_content_key

ITEM_ID = "attr_mod_001"


def _noop(*a, **k):
    return None


def build(n, provider):
    sched_mod.save_store = _noop
    sched_mod.save_stream_state = _noop
    sched_mod.save_type_store = _noop
    work = Path(tempfile.mkdtemp(prefix="m6a_why2_"))
    sch = FrameStreamScheduler(work, provider=provider)
    sch._ingest_online = _noop
    sch.recluster = _noop
    sch._recall_assignments = lambda *a, **k: ()
    for t in leipzig_stream(n):
        sch.step(t)
    return sch


def dump(n, provider):
    sch = build(n, provider)
    items = load_items()
    item = next(it for it in items if it.item_id == ITEM_ID)
    for it in items:  # cold pass (controlled evidence arrives, as in the floor)
        sch.step(it.text)

    # Re-derive this frame's candidates + recall supports exactly as step() does.
    from weilan.language_ingress.role_rules import generate_role_candidates
    cands = generate_role_candidates(
        sentence_index=sch.cursor, text=item.text, profiles=sch._profiles
    )
    supports = sch._recall_supports(cands)
    table = sch._recurrence_table()

    result = sch.step(item.text)  # scored replay
    verdict = evaluate_item(item, winners_of(result.slot_results))
    print(f"\n================ @ {n} real :: {ITEM_ID} '{item.text}' ================")
    print(f"  verdict scoreable={verdict.scoreable} correct={verdict.correct}"
          f" credited={verdict.credited} reason={verdict.reason}")
    print(f"  profiles: 红={_prof(sch,'红')} 苹果={_prof(sch,'苹果')} 放={_prof(sch,'放')} 桌={_prof(sch,'桌')}")
    for slot in result.slot_results:
        print(f"  -- slot {slot.slot_key}: winner_role={slot.final_winner_role}"
              f" deferred={slot.deferred} margin={slot.margin_final:.3f}")
        fq = dict(slot.final_q)
        for c in slot.candidates:
            key = candidate_content_key(c)
            rec_sup = supports.get(c.candidate_id, 0.0)
            print(f"       cand role={c.role_type:<16} {c.source_term}->{c.target_term}"
                  f" struct={c.pattern_evidence:.3f} field={c.profile_fit:.3f}"
                  f" recall_sup={rec_sup:.3f} recur_count={table.get(key,0)}"
                  f" final_q={fq.get(c.candidate_id,0.0):.3f}")


def _prof(sch, word):
    p = sch._profiles.get(word)
    if p is None:
        return "none"
    return f"occ={p.occurrence_count},pred={p.after_predicative_count},nom={p.after_nominal_intro_count}"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    provider = default_provider()
    for n in (int(x) for x in (sys.argv[1:] or ["0", "5000"])):
        dump(n, provider)
    return 0


if __name__ == "__main__":
    sys.exit(main())
