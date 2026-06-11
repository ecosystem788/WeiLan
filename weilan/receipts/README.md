# receipts

Machine evidence and compatibility receipts.

## Responsibility

Receipts record structured evidence for transitions and boundaries. They are not the primary source of truth when a gate or verifier exists.

## Current Rule

Trust order:

```text
agent_gate
module verifier/smoke
machine-chain receipt
compatibility receipt
historical ready flag
```

## Preferred Receipts

```bash
python -m weilan.receipts.wir_kernel
python -m weilan.receipts.semantic_dynamics_1_close
python -m weilan.receipts.memory_5_close
python -m weilan.receipts.runtime_bias_anti_monopoly_guard_7_3
python -m weilan.receipts.runtime_bias_next_decision_influence_8_0
python -m weilan.receipts.runtime_memory_trace_write_9_0
python -m weilan.receipts.runtime_memory_same_trace_recall_9_1
python -m weilan.receipts.runtime_memory_derived_bias_handoff_9_2
python -m weilan.receipts.runtime_memory_loop_influence_9_3
python -m weilan.receipts.runtime_memory_9_close
python -m weilan.receipts.percept_frame_10_0
python -m weilan.receipts.percept_frame_language_input_10_1
python -m weilan.receipts.percept_frame_memory_activation_10_2
python -m weilan.receipts.percept_frame_semantic_state_10_3
python -m weilan.receipts.percept_frame_runtime_state_10_4
python -m weilan.receipts.percept_frame_output_residue_10_5
python -m weilan.receipts.percept_frame_10_close
python -m weilan.receipts.output_readout_shadow_11_close
python -m weilan.receipts.feedback_shadow_12_close
python -m weilan.receipts.runtime_decision_output_intent_gate_13_close
python -m weilan.receipts.real_output_gate_14_close
python -m weilan.receipts.closed_loop_effect_15_close
python -m weilan.receipts.wir_incremental_operator_runtime_16_close
python -m weilan.receipts.wir_coverage_expansion_17_0
python -m weilan.receipts.wir_coverage_expansion_17_1
python -m weilan.receipts.wir_coverage_expansion_17_2
python -m weilan.receipts.wir_coverage_expansion_17_3
python -m weilan.receipts.wir_coverage_expansion_17_4
python -m weilan.receipts.wir_coverage_expansion_17_close
python -m weilan.receipts.semantic_pressure_chain_audit_close_19
python -m weilan.receipts.semantic_pressure_decision_merge_close_20
```

## Anti-Pattern

Do not recursively rebuild all prior receipt stages inside a close receipt. Use one current machine sample chain and read object state directly.

## Current WIR Coverage Expansion 17.x

`wir_coverage_expansion_17_0.py` through
`wir_coverage_expansion_17_close.py` prove the WIR coverage expansion / ingress
boundary chain. The chain defines source entry, feedback-to-next-frame,
semantic attractor/export, corpus ingress, and vector score bounded evidence
boundaries, then promotes `wir_coverage_expansion_17_close_ready` into
`weilan.agent_gate`. It keeps real corpus load, vector connection, retrieval,
external content guard bypass, runtime execution, output creation, memory
mutation, semantic mutation, frontend, scale, and self-modification false.

## Current Converted Close

`memory_5_close.py` now reads a single 5.5 machine chain and should remain fast enough for `weilan.agent_gate`.

## Current Runtime Bias 8.0

`runtime_bias_next_decision_influence_8_0.py` proves guarded
`memory_activation_light_pressure` can change a next-decision candidate while
runtime decision finalization, execution, memory writes, and output creation
remain false. It is covered by `weilan.agent_gate` through
`runtime_bias_8_0_next_decision_influence_ready`.

## Current Runtime-Memory 9.0

`runtime_memory_trace_write_9_0.py` proves the verified 8.0 runtime influence
trace can be written into an internal append-only memory store. It keeps
external persistence, recall, derived bias return, runtime execution, and output
creation false, and is covered by `weilan.agent_gate` through
`runtime_memory_trace_write_9_0_ready`.

## Current Runtime-Memory 9.1

`runtime_memory_same_trace_recall_9_1.py` proves the 9.0 written trace can be
recalled by exact `source_runtime_trace_id`. It keeps candidate return to
runtime, derived bias creation, runtime bias handoff, next-decision candidate
influence, runtime execution, and output creation false, and is covered by
`weilan.agent_gate` through `runtime_memory_same_trace_recall_9_1_ready`.

## Current Runtime-Memory 9.2

`runtime_memory_derived_bias_handoff_9_2.py` proves the 9.1 recalled same trace
can be packaged as a capped, payload-ref-only derived bias handoff for the next
runtime read. It keeps next-decision candidate influence, runtime decision
finalization, runtime execution, repeat memory write, and output creation false,
and is covered by `weilan.agent_gate` through
`runtime_memory_derived_bias_handoff_9_2_ready`.

## Current Runtime-Memory 9.3

`runtime_memory_loop_influence_9_3.py` proves runtime can read the 9.2 derived
bias handoff and influence only a next-decision candidate under guard and cap
checks. It keeps runtime decision finalization, runtime execution, repeat memory
write, and output creation false, and is covered by `weilan.agent_gate` through
`runtime_memory_loop_influence_9_3_ready`.

## Current Runtime-Memory 9.close

`runtime_memory_9_close.py` closes the 9.0-9.3 chain as one machine-readable
Runtime-Memory minimal-loop receipt: trace write, same-trace recall, derived
bias return, runtime read, and candidate influence. It is covered by
`weilan.agent_gate` through `runtime_memory_9_close_ready`.

## Current Percept Frame 10.0

`percept_frame_10_0.py` proves the minimum language-first percept frame can
carry language input, memory activation, semantic state, runtime state, and
output residue as payload-ref-only slices. It keeps next-frame candidate
creation, output readout, feedback control, runtime decision finalization,
runtime execution, memory writes, output creation, corpus, vector, and frontend
closed, and is covered by `weilan.agent_gate` through
`percept_frame_10_0_ready`.

## Current Percept Frame 10.1-10.5

The 10.x slice receipts ground every required percept-frame slice without
opening output or execution authority:

- `percept_frame_language_input_10_1.py` grounds language input as a
  current-frame difference and keeps it from becoming a command, output request,
  runtime instruction, or next-frame forcing signal.
- `percept_frame_memory_activation_10_2.py` grounds memory activation as a
  frame-local historical trace while preserving source runtime trace and budget
  limits.
- `percept_frame_semantic_state_10_3.py` grounds semantic state as frame-local
  semantic context, not external truth, corpus read, vector result, or runtime
  decision.
- `percept_frame_runtime_state_10_4.py` grounds runtime state as a frame-local
  runtime candidate trace without changing, creating, or finalizing a runtime
  candidate.
- `percept_frame_output_residue_10_5.py` grounds output residue as an empty
  frame residue boundary and keeps output readout, shadow readout, feedback,
  output intent, and real output closed.

Each receipt is covered by `weilan.agent_gate` through its matching
`percept_frame_*_ready` field.

## Current Percept Frame 10.close

`percept_frame_10_close.py` closes 10.0-10.5 as one machine-readable
percept-frame read boundary. It proves all required slices are grounded,
`frame_read_boundary_complete = True`, `future_output_must_read_from_frame =
True`, and `scattered_runtime_memory_semantic_output_reads_blocked = True`.
It keeps next-frame candidate creation, output readout, shadow readout,
feedback control, runtime decision finalization, runtime execution, memory
writes, output intent, real output, corpus, vector, and frontend closed, and is
covered by `weilan.agent_gate` through `percept_frame_10_close_ready`.

## Current Output / Feedback / Intent 11.x-15.x

- `output_readout_shadow_11_close.py` proves the first frame-sourced output
  shadow readout while keeping output intent and real output closed.
- `feedback_shadow_12_close.py` proves feedback shadow can create a guarded
  next-round readiness perturbation candidate without changing the current
  runtime candidate or overriding competition.
- `runtime_decision_output_intent_gate_13_close.py` proves a WIR-authorized
  output intent can be created under gate while real output, runtime execution,
  memory writes, feedback control, corpus, vector, and frontend remain closed.
- `real_output_gate_14_close.py` proves a WIR-authorized real output artifact
  can be created under gate while direct runtime output, runtime execution,
  memory writes, feedback control/capture, corpus, vector, frontend, and scale
  remain closed.
- `closed_loop_effect_15_close.py` proves feedback can be captured from the
  verified 14.x real output artifact, enter a next verified frame/candidate
  boundary, and change a next-round candidate from baseline while feedback
  control, runtime execution, memory writes, corpus, vector, frontend, and scale
  remain closed.

Each receipt is covered by `weilan.agent_gate` through its matching 11.x, 12.x,
13.x, 14.x, or 15.x ready field.

## 18.x Frame-Safe Language Observation to Kernel Receipts

The 18.x receipts verify the first end-to-end path from primitive language
sensation through observation evidence, WIR ingress, language-derived carriers,
kernel dynamics, to semantic deposition proposal boundary:

- `sensation_frame_reposition_18_0.py` proves the primitive text-only
  `SensationFrame` contract is defined and current text enters as a
  payload-ref-only language sensation quantum. Existing 10.x `PerceptFrame` is
  documented as a verified working-frame/read-boundary layer.
- `language_ingress_18_1.py` proves the common observation bundle can receive
  output from tokenizer, embedding, retrieval, logprob, parser, or LLM-library
  providers with mock data. Optional slots for embedding/vector, retrieval
  candidate, parser evidence, and logprob/uncertainty are defined.
- `wir_language_ingress_18_2.py` proves the LanguageObservationBundle can be
  admitted into WIR as structure with observation bundle, token/span evidence,
  offset lineage, provider evidence, and ingress event.
- `language_carrier_builder_18_3.py` proves verified WIR language ingress
  objects can be converted into kernel-compatible language-derived carriers with
  conserved q budget and bounded evidence mapping.
- `language_carrier_kernel_run_18_4.py` proves language-derived carriers can
  enter the kernel loop and produce competition/transition/next competition
  evidence projected to WIR without applying collapse/regroup.
- `semantic_deposition_proposal_18_5.py` proves a WIR-verified semantic
  deposition proposal boundary can be created from 18.4 kernel evidence without
  creating stable semantic identity, semantic attractor, or writing memory.
- `runtime_scheduler_seed_18_6.py` proves runtime can create a schedule proposal
  referencing verified WIR operators, guards, events, and input refs from the
  18.2 / 18.4 / 18.5 path, without dispatch or execution.
- `frame_safe_language_observation_to_kernel_18_close.py` proves the full
  18.0-18.6 mock chain end-to-end, checks source lineage continuity and WIR
  operator/guard/input refs continuity, and keeps runtime execution, memory
  write, output, feedback controller, corpus/vector, and self-modification closed.

Each substage and the close receipt are covered by `weilan.agent_gate`, including
`runtime_scheduler_seed_18_6_ready` and
`frame_safe_language_observation_to_kernel_18_close_ready`.

## Planned 19.x Semantic Deposition Memory Receipts

19.x will verify the memory-side path after 18.5 / 18.close:
semantic deposition proposal -> memory admission -> semantic candidate record ->
candidate store/index -> repeated trace strengthening -> recall probe -> weak
semantic pressure -> close.

19.0 should prove semantic deposition proposal admission only. It must not create
stable semantic binding, semantic attractor, stable semantic memory write,
output, runtime execution, corpus/vector connection, or self-modification.

19.x will also include an implementation maturity audit after 19.1 so that later
stages do not remain single-sample contract shells.

## Current WIR Incremental Runtime 16.x

`wir_incremental_operator_runtime_16_close.py` proves WIR can read verified
15.x closed-loop evidence and drive one bounded short/family/slow/attractor
local incremental update. It avoids full replay, verifies WIR state/dump,
preserves object counts, blocks raw text leak, and keeps unbounded runtime
execution, feedback controller, non-WIR memory update, corpus, vector,
frontend, scale, and self-modification closed.

The receipt is covered by `weilan.agent_gate` through
`wir_incremental_operator_runtime_base_ready`.

## Current WIR Coverage Expansion 17.0-17.close

`wir_coverage_expansion_17_0.py` proves the source entry for 17.x coverage
expansion. It packages verified 15.x feedback-return WIR refs and verified 16.x
incremental-operator WIR refs into a WIR state/dump, and keeps boundary
definition, corpus, vector, feedback controller, runtime execution, new output
intent/output, and self-modification closed.

`wir_coverage_expansion_17_1.py` proves the feedback-to-next-frame WIR boundary
from the verified 17.0 source entry. It defines the feedback boundary, the
next-frame feedback slice boundary, and the next-round candidate pressure
boundary while keeping semantic/corpus/vector boundaries, feedback controller,
current runtime mutation, runtime execution, memory writes, output, corpus,
vector, and self-modification closed.

`wir_coverage_expansion_17_2.py` proves the semantic attractor/export WIR
boundary from verified 17.1 evidence while keeping semantic truth,
corpus/vector reads, runtime decision, output, semantic memory mutation, and
self-modification closed.

`wir_coverage_expansion_17_3.py` proves the corpus ingress WIR boundary from
verified 17.2 evidence while keeping raw corpus/text materialization, corpus
load, retrieval, runtime decision, output, memory mutation, semantic mutation,
and self-modification closed.

`wir_coverage_expansion_17_4.py` proves vector score as bounded WIR
evidence/pressure from verified 17.3 evidence while keeping vector connection,
retrieval, score-as-truth, value materialization, runtime decision, output,
memory mutation, semantic mutation, and self-modification closed.

`wir_coverage_expansion_17_close.py` closes 17.0-17.4 as one
machine-readable receipt and is covered by `weilan.agent_gate` through
`wir_coverage_expansion_17_close_ready`.

## Current Semantic Pressure Decision Merge 20.x

20.x receipts verify the semantic pressure decision-candidate boundary chain:
20.0 boundary contract
-> 20.1 pressure-unconsumed baseline candidate
-> 20.2 bounded pressure-adjusted candidate
-> 20.3 merge diff / cap / anti-monopoly audit
-> 20.close full chain verification.

The close receipt rebuilds the current sample chain and reads real object state directly, while also checking earlier receipt readiness. It keeps decision merge candidate creation, decision merge start, runtime decision finalization, execution, output, semantic binding/attractor creation, stable semantic memory write, corpus/vector connection, and self-modification false.

Receipt files:
- `semantic_pressure_decision_merge_boundary_20_0.py`
- `semantic_pressure_decision_baseline_20_1.py`
- `semantic_pressure_decision_adjustment_20_2.py`
- `semantic_pressure_decision_merge_diff_20_3.py`
- `semantic_pressure_decision_merge_close_20.py`

Verification:
```bash
python -m weilan.receipts.semantic_pressure_decision_merge_close_20
```

## Planned 20.4 Receipts

The following receipts are planned for the 20.4a-d trajectory semantics foundation stages:

- `occurrence_type_identity_chain_20_4a.py`: verify occurrence/type identity chain and symbolic split boundary.
- `multi_step_language_carrier_kernel_run_20_4b.py`: verify multi-step kernel trajectory evidence.
- `wir_trajectory_projection_dynamic_edge_evidence_20_4c.py`: verify WIR trajectory projection and DynamicEdgeEvidence.
- `semantic_role_candidate_competition_deposition_gate_20_4d.py`: verify semantic role candidate competition and deposition gate.

These are planned receipts only. Do not list them as verified until code and gate/named verifier evidence exist.

Verification commands (planned):
```bash
python -m weilan.receipts.occurrence_type_identity_chain_20_4a
python -m weilan.receipts.multi_step_language_carrier_kernel_run_20_4b
python -m weilan.receipts.wir_trajectory_projection_dynamic_edge_evidence_20_4c
python -m weilan.receipts.semantic_role_candidate_competition_deposition_gate_20_4d
```

## Planned Semantic Validation Receipts

The following receipts are planned for the semantic validation branch between 20.close and 21.x:

- `mature_llm_library_adapter_boundary_20_5.py`: verify external LLM library remains adapter-only, providing only embedding/similarity/top-k signals without creating semantic binding or bypassing kernel dynamics.
- `small_semantic_corpus_validation_20_6.py`: validate WeiLan can convert external semantic signals into internal candidates and pressure using 30-100 small texts with similar-meaning groups and unrelated distractors, while controlling overmerge.
- `semantic_deposition_audit_20_7.py`: audit that all semantic deposition proposals originate from WeiLan kernel trace, external embeddings are used only as bounded signals, and semantic pressure is generated by WeiLan rules (competition, collapse, regroup).

These receipts ensure:
- External semantic libraries remain adapter-only
- WeiLan generates its own semantic candidates, pressure, deposition, and source trace
- Small corpus validates overmerge control
- Kernel trace is required for any semantic binding

Verification commands (planned):
```bash
python -m weilan.receipts.mature_llm_library_adapter_boundary_20_5
python -m weilan.receipts.small_semantic_corpus_validation_20_6
python -m weilan.receipts.semantic_deposition_audit_20_7
```

## Known Risks

Many old receipts are compatibility artifacts. They may be slow or declarative. Update them only when they block agent verification or misrepresent current hard gates.
