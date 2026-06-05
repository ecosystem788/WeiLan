# semantic_dynamics

Semantic adapter and readout layer.

## Responsibility

Project semantic memory structures into dynamics carriers, then hand dynamics authority to kernel. This directory does not own bottom-level competition/collapse/regroup.

## Key Files

- `carrier.py`: semantic carrier and overlay schemas.
- `projection.py`: semantic attractor to semantic carrier projection.
- `kernel_adapter.py`: semantic carrier to kernel carrier.
- `readout.py`: competition field readout over semantic carriers.
- `collapse_*`, `regroup_candidate.py`, `next_competition.py`, `cycle_*`, `multi_cycle.py`: semantic overlay compatibility path and receipts.

## Current Hard Gates

- Regroup candidates are generated only when real overlay collapse happened and the collapse contract is valid.
- If collapse is blocked, regroup is blocked and the cycle can yield.
- Stable semantic memory is not mutated by this layer.

## Verify

```bash
python -m weilan.agent_gate
python -m weilan.receipts.semantic_dynamics_1_close
```

## Upstream

`SemanticAttractorItem` and future percept-frame semantic slices.

## Downstream

Kernel carrier projection, semantic readout, and WIR semantic spine.

## Known Risks

Old semantic overlay receipts may use historical readiness semantics. Current close accepts `blocked-and-yield` as valid only when regroup does not proceed.
