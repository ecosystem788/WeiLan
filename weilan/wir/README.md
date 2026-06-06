# wir

Structure expression and verification layer.

## Responsibility

WIR describes WeiLan structures as objects, relations, events, operators, guards, states, and dumps. It is not a natural-language summary and not just Python metadata.

In the current verified stages, WIR is the structure expression, verification,
and bounded local-operator layer. 13.x output intent, 14.x real output artifact,
15.x feedback-return diff, and 16.x short/family/slow/attractor incremental
update are sourced from verified WIR operator, event, and guard evidence rather
than from a bare runtime decision. Future full runtime execution authority is
still closed.

## Key Files

- `object.py`, `relation.py`, `event.py`, `operator.py`, `guard.py`: WIR item schemas.
- `state.py`: in-memory WIR state.
- `dump.py`: serializable WIR dump.
- `verifier.py`: structural verifier.
- `kernel_projection.py`: kernel-to-WIR sample projection.
- `kernel_dynamics_projection.py`: kernel dynamics projection.
- `incremental_operator_runtime.py`: 16.x bounded WIR incremental operator
  runtime proof.
- `coverage_expansion.py`: 17.0-17.close WIR coverage expansion / ingress
  boundary definitions from verified WIR evidence.
- `semantic_spine_*`: semantic dynamics to WIR spine.

## Current Hard Gates

`WirVerifier` checks:

- registry shape;
- registry key/id alignment for state;
- relation refs closed;
- event refs closed;
- event operator refs closed;
- operator guard refs closed;
- guards passed.
- 16.close additionally verifies a WIR state/dump diff for one
  short/family/slow/attractor local update, with full replay, unbounded runtime,
  corpus/vector/frontend/scale, and self-modification closed.
- 17.0 verifies a WIR source-entry state/dump for later coverage expansion,
  without defining feedback, semantic, corpus, or vector boundaries yet.
- 17.1 verifies the feedback-to-next-frame WIR boundary while keeping feedback
  controller, current runtime mutation, runtime execution, memory write, output,
  corpus/vector, and self-modification closed.
- 17.2 verifies semantic attractor/export WIR boundaries while keeping semantic
  truth, corpus/vector readout, runtime decision, output, semantic memory
  mutation, and self-modification closed.
- 17.3 verifies corpus ingress WIR boundaries while keeping raw corpus/text
  materialization, retrieval, runtime decision, output, memory mutation,
  semantic mutation, and self-modification closed.
- 17.4 verifies vector score as bounded WIR evidence/pressure while keeping
  vector connection, retrieval, score-as-truth, value materialization, runtime
  decision, output, memory mutation, semantic mutation, and self-modification
  closed.
- 17.close verifies and gate-promotes the full 17.0-17.4 chain while keeping
  external content re-entry, runtime execution, frontend, scale, and
  self-modification closed.

## Verify

```bash
python -m weilan.agent_gate
python -m weilan.receipts.wir_kernel
python -m weilan.receipts.wir_incremental_operator_runtime_16_close
python -m weilan.receipts.wir_coverage_expansion_17_0
python -m weilan.receipts.wir_coverage_expansion_17_1
python -m weilan.receipts.wir_coverage_expansion_17_2
python -m weilan.receipts.wir_coverage_expansion_17_3
python -m weilan.receipts.wir_coverage_expansion_17_4
python -m weilan.receipts.wir_coverage_expansion_17_close
```

## Upstream

Kernel observations, semantic projections, memory/runtime structures.

## Downstream

Verified handoff envelope, output/feedback gates, and WIR runtime expansion.
13.x-16.x consume verified WIR operator/event/guard authority.

## Known Risks

WIR currently verifies structure, owns one bounded local incremental update,
and has a verified 17.close coverage expansion / ingress boundary. WIR
operators do not yet own full runtime execution, feedback controller authority,
real corpus/vector re-entry, scale re-entry, or self-modification.
