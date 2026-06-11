# WEILAN_AUDIT_LEDGER

Current as of 2026-06-11.

## A1 VoidGuard Must Be Pre-Competition

Status: fixed.

Evidence:

```bash
python -m weilan.agent_gate
```

Gate field:

```text
void_guard_prevents_invalid_holder = True
```

Code:

- `weilan/kernel/cycle.py`
- `weilan/kernel/step.py`

## A2 Collapse/Regroup Must Hard Block Invalid Distribution

Status: fixed.

Evidence:

```bash
python -m weilan.agent_gate
python -m weilan.kernel.kernel_smoke
```

Gate field:

```text
regroup_invalid_distribution_blocked = True
```

Code:

- `weilan/kernel/collapse_regroup_path.py`
- `weilan/semantic_dynamics/regroup_candidate.py`

## A3 WIR Verifier Must Check Reference Closure

Status: fixed for current WIR kernel sample and dump; still open for full WIR type and execution-contract verification.

Evidence:

```bash
python -m weilan.agent_gate
python -m weilan.receipts.wir_kernel
```

Gate fields:

```text
wir_valid_state_passed = True
wir_dangling_relation_blocked = True
```

Code:

- `weilan/wir/verifier.py`
- `weilan/wir/kernel_projection.py`
- `weilan/receipts/wir_kernel.py`

Remaining risk:

The generic WIR verifier currently checks registry shape, key/id alignment,
reference closure, operator guard refs, and guard pass state. It does not yet
fully verify operator input/output object types, guard evidence predicates, q
contracts, ontology/version rules, or non-empty ready-state requirements.

## A4 Receipt Close Must Be Agent-Usable

Status: partially fixed.

`memory_5_close` was converted from recursive receipt reconstruction to one
machine sample chain. `runtime_memory_9_close` closes 9.0-9.3 from one 9.3
object chain and is covered by the main agent gate.

Evidence:

```bash
python -m weilan.agent_gate
python -m weilan.receipts.memory_5_close
python -m weilan.receipts.runtime_memory_9_close
```

Gate field:

```text
memory_5_close_machine_chain_ready = True
runtime_memory_9_close_ready = True
```

Code:

- `weilan/receipts/memory_5_close.py`
- `weilan/receipts/runtime_memory_9_close.py`

Remaining risk: other old close receipts may still be slow or overly declarative.

## A5 Anti-Monopoly Must See Cross-Cycle Repetition

Status: fixed at signal input level.

Evidence:

```bash
python -m weilan.agent_gate
```

Gate field:

```text
anti_monopoly_repeated_promotion_detected = True
```

Code:

- `weilan/runtime/bias_anti_monopoly.py`

Remaining risk: 9.close verifies the 9.0-9.3 candidate-layer loop, 10.x builds
the language-first percept frame carrying layer, 11.x opens output shadow, 12.x
opens feedback shadow as a next-round perturbation candidate only, 13.x creates
a WIR-authorized output intent, 14.x creates a WIR-authorized real output
artifact, and 15.x proves a feedback-return candidate diff. The system still
does not finalize runtime decisions, start runtime execution, start feedback
control, write memory from feedback outside WIR, or open full WIR runtime
coverage, corpus/vector/frontend/scale.

## A6 Main Chain Must Prove Mechanism Effect

Status: fixed for first closed-loop candidate effect and first WIR local
incremental update; still a planning guard for runtime execution and scale.

Risk:

The project can drift into a mechanism preparation system or concept-field
system: many entries, bridges, shadows, handoffs, or named fields exist, but
they do not change downstream candidate selection, recall, competition,
collapse/regroup, output, or feedback paths.

Planning response:

`WEILAN_ROADMAP.md` keeps 12.x as feedback shadow, 13.x as output-intent gate,
14.x as a verified real output artifact gate, 15.x as the verified closed-loop
effect proof, and 16.x as the verified WIR Incremental Operator Runtime Base.
17.0 verifies the WIR coverage source entry, 17.1 verifies the
feedback-to-next-frame WIR boundary, 17.2 verifies semantic attractor/export,
17.3 verifies corpus ingress, 17.4 verifies vector score as bounded evidence,
and 17.close promotes the full WIR Coverage Expansion / Ingress Boundary into
the main gate. Corpus, vector, and scale re-entry remain deferred to 18.x and
must pass through those verified WIR/frame/evidence boundaries.

Evidence to require:

```text
feedback_captured_from_real_output = True
feedback_enters_next_frame = True
next_round_candidate_layer_changed = True
next_round_differs_from_baseline = True
feedback_return_source_is_wir_authorized_output = True
feedback_return_enters_verified_frame = True
next_round_wir_diff_created = True
feedback_overrides_competition = False
wir_incremental_operator_runtime_base_ready = True
wir_operator_reads_verified_state = True
local_incremental_update_used = True
memory_non_wir_update_used = False
wir_coverage_expansion_17_1_ready = True
wir_coverage_expansion_17_2_ready = True
wir_coverage_expansion_17_3_ready = True
wir_coverage_expansion_17_4_ready = True
wir_coverage_expansion_17_close_ready = True
feedback_to_next_frame_wir_boundary_defined = True
semantic_attractor_export_wir_boundary_defined = True
corpus_ingress_wir_boundary_defined = True
vector_evidence_wir_boundary_defined = True
vector_score_bounded_as_evidence = True
feedback_controller_started = False
current_runtime_candidate_changed = False
```

Verification:

```bash
python -m weilan.receipts.closed_loop_effect_15_close
python -m weilan.receipts.wir_incremental_operator_runtime_16_close
python -m weilan.receipts.wir_coverage_expansion_17_1
python -m weilan.receipts.wir_coverage_expansion_17_2
python -m weilan.receipts.wir_coverage_expansion_17_3
python -m weilan.receipts.wir_coverage_expansion_17_4
python -m weilan.receipts.wir_coverage_expansion_17_close
python -m weilan.agent_gate
```

## A7 Runtime Intent Must Bind Verified WIR Authority

Status: fixed for output intent gate; still open for runtime execution authority.

Risk:

Runtime could create an output intent or later execution path from its own
decision shell while WIR remains only a parallel verifier. That would leave the
modules conceptually connected but not actually governed by the same structure
authority.

Implementation response:

13.x Runtime Decision / Output Intent Gate binds output intent to verified WIR
operator, event, and guard references, 14.x consumes that verified intent before
creating a controlled real output artifact, 15.x preserves those WIR refs while
creating a WIR-verified feedback-return candidate diff, and 16.x lets WIR drive
one bounded local short/family/slow/attractor incremental update. WIR operators
still do not own full runtime execution, but output intent, real output
artifact, the first closed-loop effect, and the first local incremental update
are now WIR-sourced and blocked from direct runtime creation.

Evidence:

```text
intent_source_is_wir_operator = True
intent_source_wir_guard_refs_present = True
intent_source_wir_event_refs_present = True
operator_authority_verified = True
runtime_direct_intent_without_wir = False
real_output_source_is_wir_authorized_intent = True
runtime_direct_output_without_intent = False
feedback_return_source_is_wir_authorized_output = True
next_round_wir_diff_created = True
wir_operator_reads_verified_state = True
memory_incremental_update_ready = True
local_incremental_update_used = True
memory_non_wir_update_used = False
runtime_execution_started = False
```

Verification target:

```bash
python -m weilan.receipts.runtime_decision_output_intent_gate_13_close
python -m weilan.receipts.real_output_gate_14_close
python -m weilan.receipts.closed_loop_effect_15_close
python -m weilan.receipts.wir_incremental_operator_runtime_16_close
python -m weilan.agent_gate
```

## A8 External Content Must Wait For WIR Ingress Boundary

Status: open planning guard.

Risk:

Corpus, vector, or scale machinery could enter too early and become an external
controller. If retrieval results can bypass WIR, frame slices, and guards, the
system can regress into a text/vector-driven runtime instead of a WeiLan
structure-driven loop.

Planning response:

15.x proves the first WIR/frame/guard-sourced closed-loop candidate effect.
16.x proves the first WIR-driven local incremental memory update. 17.0 proves
the WIR coverage-expansion source entry from verified 15.x and 16.x evidence.
17.1 proves the feedback-to-next-frame WIR boundary. 17.2 proves the semantic
attractor/export WIR boundary without semantic truth, corpus/vector reads,
runtime decision, output, memory mutation, or self-modification. 17.3 proves
corpus ingress as payload-ref-only verified frame boundary without loading
corpus. 17.4 proves vector score as bounded evidence/pressure without
connecting vector stores or starting retrieval. 17.close promotes the full WIR
Coverage Expansion / Ingress Boundary into the main gate. Real
corpus/vector/scale re-entry is deferred to 18.x and must enter through WIR
ingress objects, verified frame slices, and bounded evidence or pressure.

Evidence to require:

```text
source_wir_incremental_operator_runtime_base_ready = True
wir_coverage_expansion_17_0_ready = True
wir_coverage_expansion_17_1_ready = True
wir_coverage_expansion_17_2_ready = True
wir_coverage_expansion_17_3_ready = True
wir_coverage_expansion_17_4_ready = True
wir_coverage_expansion_17_close_ready = True
coverage_expansion_source_bundle_ready = True
source_feedback_return_wir_refs_present = True
source_incremental_operator_wir_refs_present = True
feedback_to_next_frame_wir_boundary_defined = True
semantic_attractor_export_wir_boundary_defined = True
semantic_export_treated_as_external_truth = False
semantic_export_reads_corpus = False
semantic_export_reads_vector = False
corpus_ingress_wir_boundary_defined = True
corpus_payload_ref_only = True
corpus_enters_verified_frame_slice = True
vector_evidence_wir_boundary_defined = True
vector_score_bounded_as_evidence = True
vector_score_ref_only = True
vector_score_enters_verified_frame_slice = True
vector_score_projects_to_bounded_pressure = True
external_content_bypasses_frame_guard = False
corpus_loaded = False
vector_connected = False
retrieval_started = False
vector_score_creates_runtime_decision = False
vector_score_creates_output_intent = False
vector_score_creates_real_output = False
corpus_enters_as_wir_object = True
corpus_enters_as_frame_slice = True
vector_enters_as_bounded_evidence = True
retrieval_bypasses_wir_guard = False
retrieval_bypasses_frame_guard = False
retrieval_directly_creates_output = False
```

Verification target:

```bash
python -m weilan.receipts.wir_coverage_expansion_17_0
python -m weilan.receipts.wir_coverage_expansion_17_1
python -m weilan.receipts.wir_coverage_expansion_17_2
python -m weilan.receipts.wir_coverage_expansion_17_3
python -m weilan.receipts.wir_coverage_expansion_17_4
python -m weilan.receipts.wir_coverage_expansion_17_close
python -m weilan.receipts.scale_reentry_18_close
python -m weilan.agent_gate
```

## A9 LLM / Language Ingress Must Reach Kernel Before Semantic Deposition

Status: resolved (18.close verified).

Audit resolution:

The frame-safe language observation to kernel path has been implemented and
verified through 18.close. Current text enters as primitive language sensation
(18.0), library outputs are recorded as observation evidence (18.1), admitted
through WIR (18.2), converted to language-derived carriers (18.3), run through
kernel dynamics producing transition evidence (18.4), produce a WIR-verified
semantic deposition proposal boundary (18.5), and runtime creates a side-effect-
free schedule proposal (18.6). The full mock chain is verified through 18.close.

The missing line is:

```text
LLM / tokenizer / embedding / retrieval observation
-> WIR language ingress object
-> language-derived Carrier set
-> kernel competition / transition evidence / next competition evidence
-> WIR-verified semantic deposition proposal
-> memory candidate
```

Without this line, external libraries can accidentally become the semantic
authority. That would invert WeiLan: embedding clusters, parser labels,
retrieval results, or LLM summaries would create semantic identity before kernel
competition/collapse/regroup has produced trace evidence.

Code review notes:

- `runtime` currently implements a side-effect-free readout seed and, through
  18.6, can create a schedule proposal referencing verified WIR operators,
  guards, events, and input refs. Runtime dispatch and execution remain closed.
- `wir` has schemas, state, dump, and a structural verifier. It also participates
  in 13.x output intent authority and 16.x bounded local incremental update. The
  generic verifier is still too thin for full WIR-runtime use.
- `kernel` consumes `Carrier` objects. There is no verified language-ingress
  carrier builder yet.
- `semantic_dynamics` consumes existing semantic attractors and projects them
  toward kernel dynamics. It does not generate semantic attractors from raw
  language, corpus records, embeddings, or LLM observations.
- `memory` has semantic schemas and a WIR-consumed local update artifact, but it
  does not yet receive kernel-mediated semantic deposition candidates.

Required implementation evidence:

```text
llm_observation_bundle_created = True
llm_observation_is_payload_ref_only = True
llm_label_creates_semantic_binding = False
embedding_score_creates_semantic_identity = False
retrieval_result_creates_runtime_decision = False
wir_language_ingress_object_created = True
wir_language_ingress_state_structurally_valid = True
language_derived_carrier_set_created = True
language_carriers_enter_kernel = True
kernel_trace_from_language_carriers_created = True
kernel_regroup_or_next_competition_evidence_created = True
semantic_deposition_requires_kernel_trace = True
semantic_binding_without_kernel_trace_blocked = True
single_trace_creates_stable_attractor = False
memory_receives_only_wir_verified_deposition_candidate = True
runtime_schedules_verified_wir_operator = True
runtime_direct_llm_call_blocked = True
runtime_direct_memory_write_blocked = True
```

Verification target:

```bash
python -m weilan.receipts.sensation_frame_reposition_18_0
python -m weilan.receipts.language_ingress_18_1
python -m weilan.receipts.wir_language_ingress_18_2
python -m weilan.receipts.language_carrier_builder_18_3
python -m weilan.receipts.language_carrier_kernel_run_18_4
python -m weilan.receipts.semantic_deposition_proposal_18_5
python -m weilan.receipts.runtime_scheduler_seed_18_6
python -m weilan.receipts.frame_safe_language_observation_to_kernel_18_close
python -m weilan.agent_gate
```

These receipt names are audit targets, not implemented evidence. Do not add them
to `WEILAN_STATE.md` or treat them as current readiness until code, receipts, and
a gate or named verifier exist.

### Frame Repositioning Addendum

Current audit clarification:
Before LLM/library observation ingress, the frame concept must be repositioned.
Existing 10.x `PerceptFrame` is a verified working-frame/read-boundary layer. It
carries language input, memory activation, semantic state, runtime state, and
output residue for later output/feedback reads. It is not the primitive sensation
frame.

The primitive planned frame is `SensationFrame`. In the current text-only stage,
`SensationFrame` should contain only current language/text sensation as
payload-ref-only sensation quantum. Tokenizer, embedding, retrieval, parser, and
LLM outputs are not sensation; they are observation evidence over sensation.

Risk:
If tokenizer/embedding/retrieval/parser/LLM outputs are treated as sensation or
semantic authority, the system can again let external tools define what WeiLan
feels or understands before WIR admission and kernel dynamics.

Required evidence to add:

```text
sensation_frame_contract_defined = True
text_enters_as_language_sensation = True
sensation_frame_language_only_before_multisensor = True
library_output_enters_sensation_frame = False
library_output_is_observation_evidence = True
existing_percept_frame_10x_repositioned_as_working_frame = True
sensation_frame_projects_to_working_frame_language_slice = True
existing_10x_read_boundary_compat_preserved = True
```

Verification target:

```bash
python -m weilan.receipts.sensation_frame_reposition_18_0
python -m weilan.receipts.frame_safe_language_observation_to_kernel_18_close
python -m weilan.agent_gate
```

These receipt names are audit targets, not implemented evidence. Do not add them
to `WEILAN_STATE.md` or treat them as readiness until code, receipts, and a gate
or named verifier exist.

## A10 Semantic Trajectory Must Not Collapse Into Embedding Authority

Status: fixed for 20.4-20.7 close-hardening; remains a guard for real provider and later scale.

Risk:
External similarity or final q could bypass trajectory evidence and become semantic authority.

Evidence:

```bash
python -m weilan.receipts.semantic_trajectory_adapter_validation_close_20_4_20_7
```

Verified:
- occurrence/type identity chain exists before embedding adapter
- multi-step trajectory exists before DynamicEdgeEvidence
- DynamicEdgeEvidence is projection-layer evidence, not kernel internal state
- semantic role-slot competition exists before deposition gate
- wrong-role candidates exist and lose
- unknown_or_defer exists and loses
- only-embedding path fails
- missing DynamicEdgeEvidence fails
- missing role competition outcome fails
- insufficient winner margin fails
- external similarity direct binding fails
- stable semantic memory, semantic attractor, runtime decision, output, and decision merge remain closed

Remaining risk:
Real provider is not loaded yet. Later real sentence-transformers integration must pass the same adapter-only and negative-path checks.

## A11 External Semantic Library Must Not Become WeiLan Kernel

Status: fixed for 20.5-20.7 adapter boundary with fake provider; remains a guard for real provider integration.

Risk:
成熟 LLM 库可能绕过微澜自己的语义压力、沉淀、记忆和决策边界，直接成为语义权威。

Implementation response:
20.5 adapter boundary: external library provides only embedding/similarity/top-k signals, verified with fake provider.
20.6 small corpus validation: verify WeiLan converts signals to internal candidates/pressure using 42 samples.
20.7 semantic deposition audit: ensure all depositions originate from WeiLan kernel trace.

Evidence:
python -m weilan.receipts.mature_llm_library_adapter_boundary_20_5
python -m weilan.receipts.small_semantic_corpus_validation_20_6
python -m weilan.receipts.semantic_deposition_audit_20_7
python -m weilan.receipts.semantic_trajectory_adapter_validation_close_20_4_20_7

Verified:
real_provider_loaded = False
external_library_remains_adapter_only = True
no_model_downloaded = True
no_semantic_binding = True
no_memory_write = True
no_runtime_execution = True
no_output_created = True

Remaining risk:
Real sentence-transformers provider is not loaded yet. Later integration must pass the same adapter-only and negative-path checks.

## A12 Semantic Relation Must Come From Trajectory, Not Coactivation

Status: fixed for 20.4a-d and 20.7 close-hardening; remains a guard for later scale.

Risk:
Multi-center fields or embedding similarity may only show coactivation and importance. They cannot by themselves express role, direction, dominance, modification, predication, agent/patient reversal, or causal direction. If semantic deposition reads only final q, embedding similarity, parser labels, or static coactivation, WeiLan regresses into embedding-style semantic blur.

Implementation response:
20.4a creates occurrence/type identity chain and provisional type split boundary.
20.4b creates multi-step trajectory evidence.
20.4c projects trajectory into WIR objects and DynamicEdgeEvidence.
20.4d makes semantic role candidates compete and creates deposition gates.
20.7 audits that semantic deposition proposals originate from trajectory-derived role structure.

Evidence:
python -m weilan.receipts.occurrence_type_identity_chain_20_4a
python -m weilan.receipts.multi_step_language_carrier_kernel_run_20_4b
python -m weilan.receipts.wir_trajectory_projection_dynamic_edge_evidence_20_4c
python -m weilan.receipts.semantic_role_candidate_competition_deposition_gate_20_4d
python -m weilan.receipts.semantic_deposition_audit_20_7
python -m weilan.receipts.semantic_trajectory_adapter_validation_close_20_4_20_7

Verified:
semantic_relation_from_final_q_only = False
semantic_relation_from_embedding_similarity_only = False
semantic_relation_from_parser_claim_only = False
dynamic_edge_evidence_present = True
semantic_role_candidate_competition_completed = True
winner_margin_top2_used_as_gate = True
recall_signature_v1_created = True
raw_trajectory_layers_not_modified = True
role_outcome_written_to_derived_extensions = True
stable_semantic_memory_created = False
