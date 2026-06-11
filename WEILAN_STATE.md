# WEILAN_STATE

Current as of 2026-06-11.

## Verified Core

The practical kernel loop is treated as:

```text
Carrier -> Competition -> Holder/Oligarch -> Pressure -> Collapse -> Trace -> Regroup -> Next Competition
```

The theory is usable as an engineering axiom system, not as a completed AGI or physics proof.

## Main Gate

```bash
python -m weilan.agent_gate
```

Current expected pass fields:

```text
wir_valid_state_passed = True
wir_dangling_relation_blocked = True
void_guard_prevents_invalid_holder = True
regroup_invalid_distribution_blocked = True
anti_monopoly_repeated_promotion_detected = True
runtime_bias_8_0_next_decision_influence_ready = True
runtime_memory_trace_write_9_0_ready = True
runtime_memory_same_trace_recall_9_1_ready = True
runtime_memory_derived_bias_handoff_9_2_ready = True
runtime_memory_loop_influence_9_3_ready = True
runtime_memory_9_close_ready = True
percept_frame_10_0_ready = True
percept_frame_language_input_slice_10_1_ready = True
percept_frame_memory_activation_slice_10_2_ready = True
percept_frame_semantic_state_slice_10_3_ready = True
percept_frame_runtime_state_slice_10_4_ready = True
percept_frame_output_residue_slice_10_5_ready = True
percept_frame_10_close_ready = True
output_readout_shadow_11_close_ready = True
feedback_shadow_12_close_ready = True
runtime_decision_output_intent_gate_ready = True
real_output_gate_ready = True
closed_loop_effect_ready = True
wir_incremental_operator_runtime_base_ready = True
wir_coverage_expansion_17_close_ready = True
sensation_frame_reposition_18_0_ready = True
language_observation_bundle_18_1_ready = True
wir_language_ingress_18_2_ready = True
language_carrier_builder_18_3_ready = True
language_carrier_kernel_run_18_4_ready = True
semantic_deposition_proposal_18_5_ready = True
runtime_scheduler_seed_18_6_ready = True
frame_safe_language_observation_to_kernel_18_close_ready = True
memory_5_close_machine_chain_ready = True
gate_passed = True
```

Named close verifier outside main gate:

```bash
python -m weilan.receipts.semantic_pressure_chain_audit_close_19
```

semantic_pressure_chain_audit_close_19_ready = True

Named close verifier for 20.x:

```bash
python -m weilan.receipts.semantic_pressure_decision_merge_close_20
```

semantic_pressure_decision_merge_close_20_ready = True

Named close verifier for 20.4-20.7:

```bash
python -m weilan.receipts.semantic_trajectory_adapter_validation_close_20_4_20_7
```

semantic_trajectory_adapter_validation_close_20_4_20_7_ready = True

## Current Hardening Status

- `VoidGuard` is now used before kernel competition field construction.
- Kernel collapse/regroup now raises on q drift, invalid void boundary, or invalid regroup distribution.
- Semantic regroup now blocks when collapse was not actually applied or collapse contract failed.
- WIR verifier now checks reference closure and guard pass state.
- WIR kernel projection sample is structurally closed for state and dump verification.
- Runtime anti-monopoly can detect repeated promotion when previous adoption traces are supplied.
- `memory_5_close` uses a single machine sample chain instead of recursive receipt reconstruction.
- Runtime Bias 8.0 can let `memory_activation_light_pressure` change a
  `next_decision_candidate` under anti-monopoly and cap checks, while keeping
  runtime decision finalization, execution, memory writes, and output creation
  blocked.
- Runtime-Memory 9.0 can write the verified 8.0 runtime influence trace into an
  internal append-only memory store. The written memory item preserves
  `source_runtime_trace_id`, does not use external persistence, and does not
  start recall, derived bias return, runtime execution, or output.
- Runtime-Memory 9.1 can recall the same trace written by 9.0 through exact
  `source_runtime_trace_id` lookup. It does not return the candidate to runtime,
  create derived bias, create a runtime bias handoff, influence a next-decision
  candidate, start runtime execution, or create output.
- Runtime-Memory 9.2 can package that same-trace recall as a capped,
  payload-ref-only derived bias handoff for the next runtime read. It still does
  not influence a next-decision candidate, finalize a runtime decision, start
  runtime execution, write memory again, or create output.
- Runtime-Memory 9.3 can let the runtime read the 9.2 derived bias handoff and
  influence only a next-decision candidate from `1.0` to `1.1` under guard and
  cap checks.
- `runtime_memory_9_close` verifies the 9.0-9.3 chain as one candidate-layer
  loop: runtime trace write, same-trace recall, derived bias return, runtime
  read, and next-decision candidate influence. It keeps decision finalization,
  runtime execution, repeat memory write, external persistence, output, corpus,
  vector, and frontend all closed.
- Percept Frame 10.0 creates the minimum language-first frame carrying layer.
  It carries `language_input_slice`, `memory_activation_slice`,
  `semantic_state_slice`, `runtime_state_slice`, and `output_residue_slice` as
  payload-ref-only slices in one frame. It preserves current-frame
  participation, keeps memory activation within budget, and keeps output
  readout, feedback control, runtime decision finalization, runtime execution,
  memory writes, output creation, corpus, vector, and frontend all closed.
- Percept Frame 10.1 grounds language input as a current-frame difference. It
  does not treat language as an external command, output request, runtime
  instruction, or next-frame forcing signal.
- Percept Frame 10.2 grounds memory activation as a frame-local historical
  trace. It preserves the source runtime trace, keeps memory activation within
  budget, and does not treat memory as an external database value or controller.
- Percept Frame 10.3 grounds semantic state as frame-local semantic context. It
  does not treat semantic state as external truth, corpus read, vector result,
  runtime decision, or an override of language or memory activation.
- Percept Frame 10.4 grounds runtime state as a frame-local runtime candidate
  trace. It does not change a `next_decision_candidate`, create a next-frame
  candidate, finalize a runtime decision, start execution, or create output
  intent.
- Percept Frame 10.5 grounds output residue as an empty frame residue boundary.
  It marks no prior output and does not start output readout, shadow readout,
  feedback, output intent, or real output.
- `percept_frame_10_close` verifies the full 10.0-10.5 read boundary as one
  machine-readable entry for 11.x. All required slices are grounded, future
  output must read from the frame, and scattered runtime, memory, semantic, or
  output reads are blocked while all output and execution side effects remain
  closed.
- `output_readout_shadow_11_close` verifies the first frame-sourced output
  shadow readout. It reads only payload refs from the verified percept frame
  boundary, records what output would have read, and keeps direct scattered
  runtime, memory, semantic, or output reads blocked. Output intent, real
  output, runtime execution, feedback control, memory writes, corpus, vector,
  and frontend remain closed.
- `feedback_shadow_12_close` verifies the first feedback shadow. It reads from
  verified output shadow and frame evidence, creates a guarded next-round
  readiness perturbation candidate, and does not change the current runtime
  candidate, override competition, start feedback control, create output intent,
  create real output, start runtime execution, write memory, or connect corpus,
  vector, or frontend.
- `runtime_decision_output_intent_gate_13_close` verifies the first
  WIR-authorized output intent. It reads only verified frame, output shadow, and
  feedback shadow evidence; binds the intent to verified WIR operator, event,
  and guard references; and keeps direct runtime intent, runtime decision
  finalization, runtime execution, memory writes, feedback control, real output,
  corpus, vector, and frontend closed.
- `real_output_gate_14_close` verifies the first WIR-authorized real output
  artifact. It reads only verified 13.x output intent evidence, creates a
  controlled internal output artifact under gate, and keeps direct runtime
  output, runtime decision finalization, runtime execution, memory writes,
  feedback control/capture, corpus, vector, frontend, and scale closed.
- `closed_loop_effect_15_close` verifies the first real closed-loop effect. It
  captures feedback only from the verified 14.x real output artifact, carries
  that feedback into a next verified frame/candidate boundary, proves the
  feedback-influenced next-round candidate differs from a no-feedback baseline,
  creates a verified WIR diff for the return path, and keeps feedback control,
  runtime execution, memory writes, corpus, vector, frontend, and scale closed.
- `wir_incremental_operator_runtime_16_close` verifies the first WIR
  operator-driven incremental update path. It reads verified 15.x closed-loop
  evidence, creates a bounded short/family/slow/attractor local update artifact,
  builds and verifies a WIR state/dump diff, avoids full replay, preserves
  object counts, and keeps unbounded runtime execution, feedback control,
  non-WIR memory update, corpus, vector, frontend, scale, and self-modification
  closed.
- `wir_coverage_expansion_17_0` verifies the 17.x source entry only. It packages
  verified 15.x closed-loop feedback-return WIR refs and verified 16.x
  incremental-operator WIR refs into a WIR source-entry state/dump. It does not
  define feedback-to-next-frame, semantic export, corpus ingress, or vector
  evidence boundaries yet, and keeps corpus, vector, feedback controller,
  runtime execution, new output intent/output, and self-modification closed.
- `wir_coverage_expansion_17_1` verifies the feedback-to-next-frame WIR
  boundary. It defines WIR objects and relations for a verified feedback return
  source, next-frame feedback slice boundary, and next-round candidate pressure
  boundary. It does not start a feedback controller, change the current runtime
  candidate, start runtime execution, write memory, create new output intent or
  real output, define semantic/corpus/vector boundaries, or perform
  self-modification.
- `wir_coverage_expansion_17_2` verifies the semantic attractor/export WIR
  boundary. It defines WIR objects and relations for semantic attractor,
  semantic export, verified-frame-slice export, and bounded-pressure export
  boundaries from verified 17.1 feedback-boundary evidence. It does not treat
  semantic export as external truth, read corpus/vector, create runtime
  decisions, create output intent or real output, mutate semantic memory, load
  corpus, connect vector stores, start runtime execution, or perform
  self-modification.
- `wir_coverage_expansion_17_3` verifies the corpus ingress WIR boundary. It
  defines corpus ingress, payload-ref-only ingress, verified-frame-slice
  ingress, and bounded-pressure ingress boundaries from verified 17.2 semantic
  boundary evidence. It keeps raw corpus/text materialization, corpus load,
  vector connection, retrieval, runtime decisions, output intent, real output,
  memory writes, semantic memory mutation, runtime execution, and
  self-modification closed.
- `wir_coverage_expansion_17_4` verifies the vector score bounded evidence WIR
  boundary. It defines vector evidence, ref-only score evidence,
  verified-frame-slice evidence, and bounded-pressure evidence boundaries from
  verified 17.3 corpus ingress evidence. It keeps vector connection, retrieval,
  score-as-truth, value materialization, runtime decisions, output intent, real
  output, memory writes, semantic memory mutation, runtime execution, and
  self-modification closed.
- `wir_coverage_expansion_17_close` verifies the full 17.0-17.4 WIR coverage
  expansion / ingress boundary chain and is promoted into `weilan.agent_gate`.
  It verifies 23 WIR state objects and 18 WIR state relations across source,
  feedback, semantic, corpus, and vector evidence boundaries while keeping all
  external content re-entry, runtime execution, output creation, memory
  mutation, semantic mutation, frontend, scale, and self-modification closed.
- Sensation Frame Repositioning 18.0 defines the primitive text-only
  `SensationFrame` contract. Current text enters as a payload-ref-only language
  sensation quantum. Existing 10.x `PerceptFrame` is documented as a verified
  working-frame/read-boundary layer, not the primitive sensation frame. Library
  outputs are observation evidence over sensation, not sensation itself.
- Language Observation Bundle 18.1 creates the common observation bundle used to
  receive output from tokenizer, embedding, retrieval, logprob, parser, or
  LLM-library providers. Initial implementation uses mock data with mock
  tokenizer/span/offset as observation evidence only. Optional slots for
  embedding/vector, retrieval candidate, parser evidence, and logprob/
  uncertainty are defined but not required.
- WIR Language Ingress 18.2 admits the LanguageObservationBundle into WIR as
  structure. WIR records the observation bundle, token/span evidence, offset
  lineage, provider evidence, and ingress event through WIR objects and
  relations. This is observation admission, not semantic creation.
- Language-derived Carrier Builder 18.3 converts verified WIR language ingress
  objects into kernel-compatible carriers. These carriers are language-derived,
  not semantic carriers. Carrier q is initialized from conserved existence
  budget. Embedding/logprob/retrieval signals map only to bounded support, field
  match, pressure, or relation candidates.
- Kernel Run From Language Carriers 18.4 feeds language-derived carriers into
  the kernel loop and produces competition/transition/next competition evidence.
  The kernel runs competition, holder/oligarch readout, pressure, and transition
  trace, then projects the resulting kernel observation into WIR. This stage
  does not apply collapse/regroup; it only produces kernel transition evidence.
- Semantic Deposition Proposal 18.5 creates the first WIR-verified semantic
  deposition proposal boundary from 18.4 kernel evidence. The proposal cites
  source observation, WIR ingress, carrier set, kernel competition, transition
  trace, q conservation, and lineage refs. This stage does not create stable
  semantic identity, does not create semantic attractor, does not write stable
  semantic memory, and does not write memory candidate; it only defines the
  memory candidate boundary.
- `semantic_pressure_chain_audit_close_19` verifies the full 19.x Semantic
  Deposition Memory / Semantic Pressure Chain: semantic deposition proposal
  admission, semantic memory candidate record, candidate store/index, repeated
  trace strengthening, recall probe, semantic pressure candidate, runtime read
  boundary, and runtime influence candidate. It preserves source continuity,
  pressure value continuity at 1.2, cap continuity at 1.5, runtime read
  boundary, and runtime influence candidate boundary. It keeps runtime pressure
  return, runtime decision influence/finalization, runtime execution, output,
  semantic binding, semantic attractor, stable semantic memory write,
  corpus/vector connection, and self-modification closed.
- `semantic_pressure_decision_merge_close_20` verifies the full 20.x Semantic
  Pressure Decision Merge Boundary chain: 19.7 semantic pressure runtime
  influence candidate -> 20.0 decision merge boundary contract -> 20.1
  pressure-unconsumed baseline decision candidate -> 20.2 bounded
  pressure-adjusted decision candidate -> 20.3 merge diff / cap / anti-monopoly
  audit -> 20.close full chain verification. It proves pressure value 1.2 is
  consumed into an adjusted candidate, bounded by pressure_delta_cap = 0.1,
  producing adjusted_score = 1.1 from baseline_score = 1.0, while decision merge
  candidate creation, decision merge start, runtime decision finalization,
  execution, output, semantic binding, semantic attractor, stable semantic
  memory write, corpus/vector connection, and self-modification remain closed.
- 20.4a verifies occurrence/type identity chain and symbolic split boundary.
- 20.4b verifies multi-step language carrier trajectory with stable-support and holder-switch samples.
- 20.4c verifies WIR trajectory projection and DynamicEdgeEvidence without kernel-internal DynamicEdge.
- 20.4d verifies semantic role-slot competition and deposition gate with wrong-role losers and unknown_or_defer.
- 20.5 verifies mature LLM library adapter boundary with fake provider only; real provider is not loaded.
- 20.6 verifies controlled small semantic corpus validation with 42 samples and perturbation tests.
- 20.7 verifies semantic deposition audit and negative path audit.
- 20.4-20.7 close-hardening verifies the aggregate semantic trajectory adapter validation close.

## Open Control Gaps

- Many old receipts remain compatibility receipts and may still rebuild deep chains.
- Runtime remains side-effect-free; it has not taken real execution authority.
- 16.x has proved one WIR operator-driven local incremental update path only.
  Feedback controller authority, unbounded runtime execution authority, broader
  WIR runtime coverage, corpus/vector/scale re-entry, and self-modification are
  not implemented yet.
- WIR operators authorize output intent, real output artifact creation, the
  15.x feedback-return diff, and one 16.x local incremental update, but they do
  not yet own full runtime execution.
- 17.0-17.4 and 17.close have verified the WIR coverage source entry,
  feedback-to-next-frame boundary, semantic attractor/export boundary, corpus
  ingress boundary, and vector evidence boundary by receipt and main-gate close
  field. WIR still does not own full runtime execution, feedback controller
  authority, real corpus/vector/scale re-entry, or self-modification.
- 18.0-18.6 and 18.close have verified the frame-safe language observation to
  kernel path. The full mock chain is verified through 18.close.
  Runtime execution, output, feedback controller, corpus/vector real adapter,
  and self-modification remain closed.
- 20.4-20.7 have verified the semantic trajectory adapter validation close.
  Real provider is not loaded. Real sentence-transformers model is not
  connected. Performance is not profiled. 21.x decision merge candidate has
  not started. Runtime execution, output, stable semantic memory,
  self-modification remain closed.

## Next Mainline

The forward plan lives in `WEILAN_ROADMAP.md`.

Current completed stage:
20.4-20.7 Semantic Trajectory Adapter Validation Close

Next planning area:
Next planning area remains in WEILAN_ROADMAP.md and should be decided after reviewing the verified 20.4-20.7 close-hardening state.

18.x has verified the legal entrance for semantic deposition. The current gap is
not adding more external input providers, but verifying whether semantic
deposition proposals can enter memory admission and become semantic candidates
that can be recorded, strengthened, recalled, and form weak pressure.

Current semantic status:
- WeiLan has verified the legal entrance for semantic deposition.
- WeiLan has not yet verified stable semantic memory, semantic binding,
  semantic attractor, recall-induced semantic pressure, or multi-cycle semantic
  consolidation.
- 19.x is responsible for testing whether semantic deposition proposals can
  become memory-side semantic candidates and later influence the system through
  guarded recall/pressure.

8.x is verified through `runtime_bias_8_0_next_decision_influence_ready` in
`weilan.agent_gate`. No separate 8.close receipt is required while 8.x contains
only the 8.0 gate-covered slice.

9.x is verified through `runtime_memory_9_close_ready` in `weilan.agent_gate`.
10.x is verified through `percept_frame_10_close_ready` in
`weilan.agent_gate`.
11.x is verified through `output_readout_shadow_11_close_ready` in
`weilan.agent_gate`.
12.x is verified through `feedback_shadow_12_close_ready` in
`weilan.agent_gate`.
13.x is verified through `runtime_decision_output_intent_gate_ready` in
`weilan.agent_gate`.
14.x is verified through `real_output_gate_ready` in `weilan.agent_gate`.
15.x is verified through `closed_loop_effect_ready` in `weilan.agent_gate`.
16.x is verified through `wir_incremental_operator_runtime_base_ready` in
`weilan.agent_gate`.
17.0 is verified through
`python -m weilan.receipts.wir_coverage_expansion_17_0`.
17.1 is verified through
`python -m weilan.receipts.wir_coverage_expansion_17_1`.
17.2 is verified through
`python -m weilan.receipts.wir_coverage_expansion_17_2`.
17.3 is verified through
`python -m weilan.receipts.wir_coverage_expansion_17_3`.
17.4 is verified through
`python -m weilan.receipts.wir_coverage_expansion_17_4`.
17.x is verified through `wir_coverage_expansion_17_close_ready` in
`weilan.agent_gate` and through
`python -m weilan.receipts.wir_coverage_expansion_17_close`.
18.0 is verified through
`sensation_frame_reposition_18_0_ready` in `weilan.agent_gate`.
18.1 is verified through
`language_observation_bundle_18_1_ready` in `weilan.agent_gate`.
18.2 is verified through
`wir_language_ingress_18_2_ready` in `weilan.agent_gate`.
18.3 is verified through
`language_carrier_builder_18_3_ready` in `weilan.agent_gate`.
18.4 is verified through
`language_carrier_kernel_run_18_4_ready` in `weilan.agent_gate`.
18.5 is verified through
`semantic_deposition_proposal_18_5_ready` in `weilan.agent_gate`.
The hard boundary for 18.x is: language/library observation must first enter as
primitive language sensation, then as observation evidence through WIR ingress,
become language-derived carriers, run through kernel dynamics, and only then
produce a WIR-verified semantic deposition proposal. Library outputs must not be
treated as primitive sensation or semantic authority before kernel dynamics.

Planning note:

```text
13.x is now verified as the Runtime Decision / Output Intent Gate.
14.x is now verified as the Real Output Gate.
15.x is now verified as the Closed Loop Effect Proof.
16.x is now verified as the WIR Incremental Operator Runtime Base.
17.0 is now verified as the WIR Coverage Source Entry.
17.1 is now verified as the Feedback-to-Next-Frame WIR Boundary.
17.2 is now verified as the Semantic Attractor / Export WIR Boundary.
17.3 is now verified as the Corpus Ingress WIR Boundary.
17.4 is now verified as the Vector Score Bounded Evidence Boundary.
17.close is now verified as the WIR Coverage Expansion / Ingress Boundary close.
18.0 is now verified as Sensation Frame Repositioning.
18.1 is now verified as Language Observation Bundle.
18.2 is now verified as WIR Language Ingress.
18.3 is now verified as Language-derived Carrier Builder.
18.4 is now verified as Kernel Run From Language Carriers.
18.5 is now verified as Semantic Deposition Proposal boundary.
18.6 is now verified as Runtime Scheduler Seed.
18.close is now verified as Frame-Safe Language Observation to Kernel close.
19.x is now verified as Semantic Deposition Memory / Semantic Pressure Chain.
20.x is now verified as Semantic Pressure Decision Merge Boundary by:
python -m weilan.receipts.semantic_pressure_decision_merge_close_20
20.4a is now verified as Occurrence-Type Identity Chain / Type Split Boundary.
20.4b is now verified as Multi-step Language Carrier Kernel Run.
20.4c is now verified as WIR Trajectory Projection / DynamicEdgeEvidence.
20.4d is now verified as Semantic Role Candidate Competition / Deposition Gate.
20.5 is now verified as Mature LLM Library Adapter Boundary (fake provider only).
20.6 is now verified as Small Semantic Corpus Validation (42 samples).
20.7 is now verified as Semantic Deposition Audit.
20.4-20.7 close-hardening is now verified by:
python -m weilan.receipts.semantic_trajectory_adapter_validation_close_20_4_20_7
Future: WIR-guided Self-modification Proposal (deferred).
```

This keeps runtime decision or output-intent commitment separate from the first
controlled real output artifact, keeps closed-loop effect proof before WIR
operator runtime, and keeps corpus/vector/scale re-entry behind WIR incremental
operator and ingress-boundary proof. WIR is currently a verified structure
authority for output intent and 14.x real output artifact creation, not an
execution owner; 14.x has consumed the verified 13.x intent before opening real
output, 15.x has proved the first closed-loop effect, 16.x has proved the first
bounded WIR operator-driven incremental update, and 17.x has closed the WIR
ingress/evidence boundaries that external corpus/vector/scale must pass through
before external content pressure is reintroduced.

## Trust Order

1. `weilan.agent_gate`
2. Module-specific verifier or smoke command
3. Machine-chain receipt
4. Directory README
5. Logs and historical stage notes
6. Old ready flags without current verifier support
