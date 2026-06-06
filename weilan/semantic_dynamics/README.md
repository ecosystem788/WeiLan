# semantic_dynamics

Semantic adapter and readout layer.

## Responsibility

Project semantic memory structures into dynamics carriers, then hand dynamics
authority to kernel. This directory does not own bottom-level competition,
collapse, regroup, semantic memory writes, or semantic attractor creation.

The current semantic dynamics layer consumes existing semantic memory structures.
It can project a `SemanticAttractorItem` into a `SemanticCarrier`, adapt semantic
carriers into kernel carriers, and read dynamics over those carriers. It does not
create stable semantic attractors from raw language, corpus records, embeddings,
or LLM observations.

Semantic deposition is a separate future responsibility. It should use kernel
competition, collapse, trace, regroup, q-conservation, and lineage evidence to
propose semantic bindings before memory can preserve them.

## Key Files

- `carrier.py`: semantic carrier and overlay schemas.
- `projection.py`: semantic attractor to semantic carrier projection.
- `kernel_adapter.py`: semantic carrier to kernel carrier.
- `readout.py`: competition field readout over semantic carriers.
- `collapse_*`, `regroup_candidate.py`, `next_competition.py`, `cycle_*`, `multi_cycle.py`: semantic overlay compatibility path and receipts.

## Current Implemented Role

- Reads existing semantic memory structures.
- Projects semantic attractors into semantic carriers.
- Adapts semantic carriers into kernel carriers.
- Provides readout over semantic carrier competition fields.
- Keeps stable semantic memory unmodified.

## Needed For Semantic Deposition

A future semantic deposition path should not be implemented as a direct extension
of `projection.py`. It should be a kernel-mediated path with its own receipt:

```text
language-derived carriers -> kernel competition/collapse/regroup
-> kernel trace and regroup evidence -> semantic deposition proposal
-> WIR verification -> memory candidate
```

The key rule is: no kernel trace, no semantic binding proposal.

## Current Hard Gates

- Regroup candidates are generated only when real overlay collapse happened and the collapse contract is valid.
- If collapse is blocked, regroup is blocked and the cycle can yield.
- Stable semantic memory is not mutated by this layer.
- 17.2 WIR coverage defines semantic attractor/export boundaries as structure
  only; it does not convert semantic export into external truth, corpus/vector
  readout, runtime decisions, output, or semantic memory mutation.
- 17.close preserves that semantic boundary while adding corpus ingress and
  vector evidence boundaries; semantic state still cannot be overwritten by
  corpus/vector re-entry.

## Verify

```bash
python -m weilan.agent_gate
python -m weilan.receipts.semantic_dynamics_1_close
```

## Upstream

`SemanticAttractorItem` and future percept-frame semantic slices.

Future semantic deposition should provide WIR-verified, kernel-mediated semantic
binding candidates, not direct LLM labels or embedding clusters.

## Downstream

Kernel carrier projection, semantic readout, and WIR semantic spine.

## Known Risks

Old semantic overlay receipts may use historical readiness semantics. Current close accepts `blocked-and-yield` as valid only when regroup does not proceed.

The language-to-semantic production path is not implemented here. Treating
semantic dynamics projection as semantic attractor generation would invert the
architecture: attractors would be supplied before kernel-mediated deposition has
occurred.
