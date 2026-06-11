# kernel

Dynamics authority layer.

## Responsibility

Kernel owns the bottom-level loop:

```text
Carrier -> Competition -> Holder/Oligarch -> Pressure -> Collapse -> Trace -> Regroup -> Next Competition
```

No higher layer may bypass this loop when claiming dynamics control.

Kernel consumes carriers. A language sentence, corpus record, LLM observation,
embedding score, parser output, or semantic label is not a kernel input by
itself. Future language or LLM data must first be admitted as structure, converted
into language-derived carriers, and then enter the kernel loop.

Semantic deposition must be downstream of kernel evidence. A semantic binding or
semantic attractor should require kernel competition, collapse, trace, regroup,
q-conservation, and lineage evidence. LLM observations and WIR ingress objects
may provide sources and pressure, but they should not create semantic identity
before kernel dynamics has run.

## Key Files

- `carrier.py`: carrier schema.
- `existence.py`: conserved q budget.
- `guards.py`: `VoidGuard`, `ConservationGuard`.
- `operators.py`: `CompetitionOperator`, `OligarchDetector`, `CollapseGate`, `RegroupContractReader`.
- `cycle.py`: read-only competition/cycle contract.
- `step.py`: committed kernel state step.
- `collapse_regroup_path.py`: hardened collapse/regroup path.
- `transition_observation.py`: kernel transition observation.
- `observation_wir_projection.py`: kernel observation to WIR projection.
- `observation_wir_verifier.py`: WIR projection verifier for kernel observation.
- `verified_wir_handoff.py`: verified WIR handoff envelope for runtime and future consumers.
- `kernel_smoke.py`: kernel smoke check.
- `KERNEL-PRINCIPLE-CONTRACT.md`: long-form principle contract.

## Current Implemented Role

- Kernel accepts `Carrier` objects as dynamics participants.
- Kernel preserves q conservation through hardened guards.
- Kernel owns competition, holder/oligarch readout, pressure, collapse, trace,
  regroup, and next-competition opening.
- Kernel observations can be projected into WIR and verified before handoff.

## Needed For Language / LLM Ingress

A future language ingress path should provide:

```text
LLM or tokenizer observation -> WIR language ingress object
-> language-derived Carrier set -> kernel run
-> kernel trace / collapse / regroup evidence
-> semantic deposition proposal
```

The kernel side of that work needs:

- a carrier builder that converts verified language ingress objects into carriers;
- q initialization rules that use conserved existence budget rather than LLM semantic importance;
- support and pressure mapping for embedding/logprob/retrieval evidence;
- a receipt proving language-derived carriers actually enter kernel dynamics;
- a downstream rule that semantic binding proposals cite kernel trace/regroup evidence.

## Current Hard Gates

- Active carriers must pass `VoidGuard` before competition field construction.
- q must be conserved after collapse/regroup.
- collapse/regroup must not produce void-boundary-invalid carriers.
- regroup distribution must reduce max q, not decrease effective count, and not decrease entropy.

## Verify

```bash
python -m weilan.agent_gate
python -m weilan.kernel.kernel_smoke
```

## Upstream

Raw or projected carriers from semantic, memory, runtime, or future percept-frame
and language-ingress layers.

## Downstream

WIR projection, runtime read view, memory trace, semantic deposition evidence,
and future output/feedback slices.

## Known Risks

Historical receipts may still describe earlier softer gate behavior. Trust current
gate output over old ready fields.

18.x has verified a mock language-observation-to-kernel chain using language-derived structural carriers. The planned 20.4a-d work upgrades this into real occurrence/type carriers and multi-step trajectory semantics.

Kernel internals should not be modified to store DynamicEdge. DynamicEdgeEvidence is derived at the WIR projection layer in 20.4c from holder, pressure state, support evidence, trace, and trajectory observations. PressureState remains a dynamics quantity, not a semantic relation.
