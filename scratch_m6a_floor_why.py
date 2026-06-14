"""Scratch follow-up: show the actual real-news sentences that polluted the
recall store and flipped attr_mod_001 '红苹果放在桌上' at 5k.

Builds the 5k deposition store (records-only, faithful) and dumps, for the two
suspect content-keys, the lineage sentence_refs mapped back to their Leipzig
source text — separating real-news frames (index < N) from controlled cold-pass
frames (index >= N)."""

import re
import sys
import tempfile
from pathlib import Path

import weilan.runtime.scheduler as sched_mod
from weilan.lab.m6a_scale_probe import leipzig_stream
from weilan.language_ingress.embedding_provider import default_provider
from weilan.memory.deposition import distinct_source_count, recall_eligible
from weilan.runtime.scheduler import FrameStreamScheduler

N = int(sys.argv[1]) if len(sys.argv) > 1 else 5000


def _noop(*a, **k):
    return None


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    provider = default_provider()
    sched_mod.save_store = _noop
    sched_mod.save_stream_state = _noop
    sched_mod.save_type_store = _noop

    texts = list(leipzig_stream(N))  # index -> real-news text (0..N-1)
    work = Path(tempfile.mkdtemp(prefix="m6a_why_"))
    sch = FrameStreamScheduler(work, provider=provider)
    sch._ingest_online = _noop
    sch.recluster = _noop
    sch._recall_assignments = lambda *a, **k: ()
    for t in texts:
        sch.step(t)

    print(f"=== records touching 苹果, recall-eligible, @ {N} real ===")
    for key, rec in sorted(sch.records.items(), key=lambda kv: -kv[1].strength):
        role, src, tgt, neg = key
        if "苹果" not in (src, tgt):
            continue
        if not recall_eligible(rec):
            continue
        srcs = sorted({e.sentence_ref for e in rec.lineage})
        print(
            f"\n[{role}] {src}->{tgt} neg={neg} strength={rec.strength:.3f}"
            f" distinct_sources={distinct_source_count(rec)} win_count={rec.win_count}"
        )
        for ref in srcs:
            m = re.search(r"(\d+)", ref)
            idx = int(m.group(1)) if m else -1
            in_real = 0 <= idx < N
            origin = "REAL-NEWS" if in_real else "other"
            text = texts[idx] if in_real else "(non-real frame)"
            print(f"    {ref} [{origin}] {text}")


if __name__ == "__main__":
    sys.exit(main())
