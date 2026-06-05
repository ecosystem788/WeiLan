# wir

Structure expression and verification layer.

## Responsibility

WIR describes WeiLan structures as objects, relations, events, operators, guards, states, and dumps. It is not a natural-language summary and not just Python metadata.

In the current verified stages, WIR is the structure expression and verification
layer. 13.x output intent authority is sourced from verified WIR operator,
event, and guard evidence rather than from a bare runtime decision. Future
runtime execution authority is still closed.

## Key Files

- `object.py`, `relation.py`, `event.py`, `operator.py`, `guard.py`: WIR item schemas.
- `state.py`: in-memory WIR state.
- `dump.py`: serializable WIR dump.
- `verifier.py`: structural verifier.
- `kernel_projection.py`: kernel-to-WIR sample projection.
- `kernel_dynamics_projection.py`: kernel dynamics projection.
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

## Verify

```bash
python -m weilan.agent_gate
python -m weilan.receipts.wir_kernel
```

## Upstream

Kernel observations, semantic projections, memory/runtime structures.

## Downstream

Verified handoff envelope and future WIR runtime.
13.x output intent gate consumes verified WIR operator/event/guard authority.

## Known Risks

WIR currently verifies structure and authorizes output intent. WIR operators do
not yet own execution authority. 14.x real output must consume the verified
13.x WIR-authorized output intent before opening user-facing output.
