# weilan

Main Python package for WeiLan.

## Layer Roles

```text
kernel              dynamics authority over carriers, q, competition, collapse, trace, regroup
wir                 internal structure carrier: objects, relations, events, operators, guards, dumps
runtime             current readout seed; target WIR-authorized scheduler / running layer
semantic_dynamics   adapter/readout over existing semantic carriers
memory              append-only trace, index, recall, bias handoff, local update artifact, future deposition store
percept_frame       10.x verified working-frame/read boundary; 18.x will add primitive language-only SensationFrame
output              shadow readout, WIR-authorized intent, real output artifact
feedback            shadow feedback candidate and closed-loop effect proof
receipts            machine evidence and compatibility receipts
```

`kernel` owns the bottom-level dynamics. Other layers may project, read, package,
verify, schedule, or hand off structure, but they do not redefine competition,
collapse, or regroup.

`wir` is the internal structure carrier. Runtime should eventually schedule and
run verified WIR operators rather than directly controlling Python modules or
external providers.

`runtime` is currently implemented as a side-effect-free readout seed. Its target
role is the running and coordination layer: read verified WIR state, propose or
schedule verified WIR operators, observe resulting WIR events, and decide which
verified step should be attempted next.

Future language, corpus, vector, or LLM libraries should enter as observation
sources. Their output should be admitted through WIR, converted into carriers,
run through kernel dynamics, and only then become evidence for semantic
deposition.

Before library observation, current text should first be represented as primitive
language sensation. In the text-only stage, the first frame content is the
language sensation itself. Tokenizer, embedding, retrieval, parser, and LLM
outputs are observation evidence over that sensation, not the sensation layer
itself.

## Target Data Path For Language / LLM Ingress

```text
current text sensation
-> SensationFrame
-> LanguageObservationBundle
-> WIR ingress objects
-> language occurrence carriers
-> provisional type carriers / instance_of WIR chain
-> multi-step kernel trajectory
-> WIR TrajectoryBundle / DynamicEdgeEvidence
-> semantic role candidate competition
-> WIR-verified semantic deposition proposal
-> memory admission
-> semantic candidate record
-> candidate store/index
-> strengthening / recall / weak pressure
-> runtime read boundary
-> runtime influence candidate
```

This path is verified through 19.audit_close at candidate boundary only. It still does not create stable semantic memory, semantic binding, semantic attractor, runtime decision finalization, runtime execution, output, real corpus/vector adapters, or self-modification.

The LLM/library side provides observations. It should not create semantic
bindings, semantic attractors, runtime decisions, or memory writes directly.

Existing 10.x PerceptFrame remains the working-frame/read-boundary layer used by
output and feedback; SensationFrame is the planned primitive frame layer for 18.x.

## Agent Entry

Before module work, read:

```text
WEILAN_AGENT_CONTEXT.md
WEILAN_STATE.md
WEILAN_AUDIT_LEDGER.md
```

Then read only the README for the target module.

## Main Verification

```bash
python -m weilan.agent_gate
```

Supplemental checks:

```bash
python -m weilan.kernel.kernel_smoke
python -m weilan.receipts.wir_kernel
python -m weilan.receipts.semantic_dynamics_1_close
python -m weilan.receipts.memory_5_close
```

## Current Implemented State

- Runtime execution is not started as a full running layer.
- WIR-authorized output intent, controlled real output artifact, first
  closed-loop candidate effect, one WIR-driven local incremental update, and the
  full 17.x WIR coverage expansion / ingress boundary are created and covered by
  the main gate.
- Corpus/vector/frontend are not connected by the core gate.
- Vector score is defined only as a bounded WIR evidence boundary, not as a
  connected vector store or retrieval path.
- Memory is a controlled trace/index/recall/bias handoff plus bounded local
  update artifact, not autonomous learning.
- Semantic dynamics consumes existing semantic memory structures and projects
  them toward kernel dynamics. It does not create semantic attractors from raw
  language or LLM output.
- WIR verifies structure and owns one bounded local incremental update path,
  plus source, feedback-to-next-frame, semantic attractor/export, corpus ingress,
  and vector evidence boundaries, but does not yet execute as the primary
  runtime substrate.
- 19.x Semantic Deposition Memory / Semantic Pressure Chain is now verified by
  `semantic_pressure_chain_audit_close_19`. It proves the chain from 18.5
  semantic deposition proposal to memory admission, candidate record,
  store/index, repeated trace strengthening, recall probe, semantic pressure
  candidate, runtime read boundary, and runtime influence candidate. It keeps
  runtime decision finalization, execution, output, stable semantic memory,
  semantic binding/attractor creation, and self-modification closed.

## Missing Main Chain For Language / LLM Work

The old mock chain through 18.x and the 19.x candidate-pressure chain are verified at candidate boundary. The 20.4-20.7 semantic trajectory adapter validation close has been verified:

- 20.4a: occurrence/type identity chain and symbolic split boundary.
- 20.4b: multi-step language carrier kernel run with stable-support and holder-switch trajectory samples.
- 20.4c: WIR trajectory projection and DynamicEdgeEvidence (projection-layer evidence only).
- 20.4d: semantic role-slot competition and deposition gate with wrong-role losers and unknown_or_defer.
- 20.5: mature LLM library adapter boundary with fake provider only.
- 20.6: controlled small semantic corpus validation with 42 samples and perturbation tests.
- 20.7: semantic deposition audit and negative path audit.
- 20.4-20.7 close-hardening: aggregate semantic trajectory adapter validation close.

Runtime execution, output, stable semantic memory, semantic attractor, real provider, and decision merge remain closed. The next implementation area should be chosen after reviewing WEILAN_ROADMAP.md.

Existing 10.x PerceptFrame remains the working-frame/read-boundary layer used by
output and feedback; SensationFrame is the planned primitive frame layer for 18.x.
