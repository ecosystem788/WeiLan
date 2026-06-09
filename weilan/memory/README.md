# memory

Controlled memory trace, index, recall, bias handoff, and deposition layer.

## Responsibility

Memory stores append-only runtime traces, builds structural indexes, creates
recall candidates, packages light bias handoffs, and in 16.x exposes one bounded
short/family/slow/attractor incremental update artifact. It does not own kernel
dynamics, full runtime execution, external persistence, or autonomous learning.

In the longer architecture, memory is also the place where verified structure can
be deposited. That deposition must be sourced from verified dynamics evidence,
not from raw language, LLM labels, embedding clusters, or direct runtime writes.
For language-derived semantics, memory should eventually receive WIR-verified,
kernel-mediated semantic deposition candidates.

## Key Files

- `commit.py`: commit proposal, guard, record, store, index.
- `trace_write.py`: 9.0 internal append-only store for runtime influence traces.
- `trace_recall.py`: 9.1 exact same-trace recall by `source_runtime_trace_id`.
- `trace_bias_handoff.py`: 9.2 same-trace recall derived-bias handoff.
- `incremental_update.py`: 16.x short/family/slow/attractor local update artifact consumed by WIR.
- `recall.py`: query, guard, candidate, link, context, bias, consumption record.
- `handoff.py`: runtime-bias handoff guard, item, envelope.
- `structure.py`: structural memory schemas.
- `semantic.py`: semantic memory schemas.

## Current Implemented Role

- Internal append-only trace storage.
- Exact same-trace recall.
- Derived-bias handoff for next runtime read.
- Structural memory schemas.
- Semantic memory schemas.
- One bounded local short/family/slow/attractor update artifact consumed through WIR 16.close.

## Future Semantic Deposition Role

A future semantic deposition path should write into memory only after kernel and
WIR evidence exists:

```text
language-derived carriers -> kernel competition/collapse/regroup
-> kernel trace / regroup evidence -> semantic deposition proposal
-> WIR verification -> memory candidate
```

Memory should then support staged promotion:

```text
single kernel trace -> semantic deposition proposal
repeated compatible proposals -> semantic binding candidate
stable compatible bindings -> semantic attractor candidate
```

Stable semantic memory should not be overwritten directly by LLM output, vector
score, retrieval result, parser label, runtime decision, or corpus text.

## Current Hard Gates

- Commit records are append-only and payload-ref-only.
- Store is internal and append-only.
- Recall is index-only.
- Bias is light and capped.
- Handoff permits next runtime read but not next runtime execution.
- 9.0 runtime trace writes are internal and append-only.
- 9.1 same-trace recall is exact-id and does not create derived bias or runtime handoff.
- 9.2 creates a capped, payload-ref-only derived bias handoff from the same recalled trace and allows only the next runtime read.
- 9.close verifies that 9.x reaches runtime candidate influence through the derived-bias handoff.
- 16.close creates one local short/family/slow/attractor update artifact from verified closed-loop evidence, but the update is accepted only through WIR operator/runtime verification.
- Full replay is avoided, raw text leak is blocked, object counts are preserved, and external persistence remains closed.

## Verify

```bash
python -m weilan.agent_gate
python -m weilan.receipts.memory_5_close
python -m weilan.receipts.runtime_memory_trace_write_9_0
python -m weilan.receipts.runtime_memory_same_trace_recall_9_1
python -m weilan.receipts.runtime_memory_derived_bias_handoff_9_2
python -m weilan.receipts.runtime_memory_9_close
python -m weilan.receipts.wir_incremental_operator_runtime_16_close
```

## Upstream

Runtime side-effect-free decision and guarded 8.0/9.3 next-decision influence traces.

Future upstream for semantic deposition should be WIR-verified, kernel-mediated
semantic deposition candidates, not direct LLM provider output.

## Downstream

Language percept frame, verified closed-loop effect, WIR incremental operator
runtime, and future semantic memory readout.

## Known Risks

Some old memory receipts still rebuild deep source chains. `memory_5_close` and
`runtime_memory_9_close` are the preferred close checks for their segments. 9.x
does not use external persistence and should not be treated as autonomous
learning or runtime execution. 16.x creates only a WIR-consumed local update
artifact, not a broad memory writer.

The real language-to-semantic deposition path is not implemented yet. Treating
semantic memory schemas as proof that language can already create semantic
attractors would be incorrect.

## Planned 19.x Semantic Deposition Memory

Existing 5.x memory commit/recall modules are runtime-trace memory gates. They
are useful as patterns for append-only guards, payload-ref-only records,
store/index, and recall-side bias, but 19.x should not directly reuse them as if
semantic deposition proposals were runtime decisions.

19.x should define semantic deposition memory admission and candidate records
from 18.5 proposal evidence.
