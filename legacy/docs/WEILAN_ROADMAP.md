# WEILAN_ROADMAP

Current as of 2026-06-11.

This file is the forward execution plan for agent work. It is mutable, but it is
not a chronological log and not a proof source. Current implemented truth comes
from `WEILAN_STATE.md` plus gates and verifiers.

## How To Use This File

Use this file when starting a new stage, changing the stage order, or deciding
which receipts and gates must be built next.

Do not use this file to prove that a stage is complete. Completion must be
promoted through code, receipts, gates, and `WEILAN_STATE.md`.

## Status Model

Each stage uses one status:

```text
planned      Defined but not started.
active       Current implementation target.
implemented  Code and machine evidence exist.
verified     Included in the main gate or a named verifier.
superseded   Replaced by a newer stage definition.
blocked      Cannot proceed without a theory or engineering decision.
```

Promotion rules:

- `planned -> active`: stage has entry evidence and hard boundaries.
- `active -> implemented`: code and receipt exist.
- `implemented -> verified`: stage is covered by `weilan.agent_gate` or a named verifier.
- `verified -> WEILAN_STATE.md`: only durable current truth is summarized in state.
- `superseded`: keep a short reason and replacement pointer; do not silently delete.

## Stage Spec Format

Each stage should keep this shape:

```text
Status:
Goal:
Entry evidence:
Allowed change:
Forbidden change:
Completion evidence:
Verification command:
Implementation binding:
Roadmap mutation note:
```

This format exists because roadmap items will often become implementation. The
`Implementation binding` field records which module, receipt, or gate absorbed
the plan once it is no longer just planning.

## Current Route

```text
8.x  Bias Controlled Next-Decision Influence
9.x  Runtime-Memory Minimal Loop
10.x Language-First Percept Frame
11.x Output Readout Shadow
12.x Feedback Shadow
13.x Runtime Decision / Output Intent Gate
14.x Real Output Gate
15.x Closed Loop Effect Proof
16.x WIR Incremental Operator Runtime Base
17.x WIR Coverage Expansion / Ingress Boundary
18.x Frame-Safe Language Observation to Kernel
19.x Semantic Deposition Memory / Semantic Pressure Chain
20.x Semantic Pressure Decision Merge Boundary, verified by named close receipt
20.4a Occurrence-Type Identity Chain / Type Split Boundary, verified by named receipt
20.4b Multi-step Language Carrier Kernel Run, verified by named receipt
20.4c WIR Trajectory Projection / DynamicEdgeEvidence, verified by named receipt
20.4d Semantic Role Candidate Competition / Deposition Gate, verified by named receipt
20.5 Mature LLM Library Adapter Boundary, verified by named receipt, fake provider boundary only
20.6 Small Semantic Corpus Validation, verified by named receipt, controlled corpus 42 samples
20.7 Semantic Deposition Audit, verified by named receipt
20.4-20.7 close-hardening, verified by aggregate named receipt
21.x Decision Merge Candidate, planned
```

## 8.x Bias Controlled Next-Decision Influence

Status: verified.

Goal:
Allow a guarded memory pressure candidate to affect the next decision candidate
for the first time.

Entry evidence:

- `runtime_bias_7_close_ready = True`
- `pressure_candidate_readable_for_next_decision_context = True`
- `controlled_next_decision_influence_still_closed = True`

Allowed change:

- A pressure candidate may change a `next_decision_candidate`.
- Influence must remain within cap and pass anti-monopoly guard checks.

Forbidden change:

- Do not finalize a runtime decision.
- Do not start runtime execution.
- Do not write memory.
- Do not create output.
- Do not connect corpus, vector, frontend, or external scale machinery.

Completion evidence:

```text
source_runtime_bias_7_close_ready = True
pressure_readable = True
anti_monopoly_guard_checked = True
influence_within_cap = True
next_decision_candidate_changed = True
runtime_decision_finalized = False
runtime_execution_started = False
memory_write_performed = False
output_created = False
runtime_bias_8_0_next_decision_influence_ready = True
```

Verification command:

```bash
python -m weilan.receipts.runtime_bias_next_decision_influence_8_0
python -m weilan.agent_gate
```

Implementation binding:

- Runtime module: `weilan/runtime/bias_next_decision_influence.py` for 8.0.
- Receipt: `weilan/receipts/runtime_bias_next_decision_influence_8_0.py`.
- Main gate field: `runtime_bias_8_0_next_decision_influence_ready`.

Roadmap mutation note:
8.x is closed by the 8.0 implementation plus main gate coverage. Do not create
a separate 8.close receipt unless future 8.x sub-stages add distinct behavior
that needs aggregation.

### 8.0 Runtime Bias Next-Decision Influence

Status: verified.

Goal:
Let cycle-1 dry-read `memory_activation_light_pressure` change a
`next_decision_candidate` for the first time.

Entry evidence:

- `runtime_bias_7_close_ready = True`
- `pressure_candidate_readable_for_next_decision_context = True`
- `controlled_next_decision_influence_still_closed = True`

Allowed change:

- The next-decision candidate id and score may change under anti-monopoly and
  cap checks.

Forbidden change:

- Do not finalize a runtime decision.
- Do not start runtime execution.
- Do not write memory.
- Do not create output.
- Do not connect corpus, vector, frontend, or external scale machinery.

Completion evidence:

```text
source_runtime_bias_7_close_ready = True
pressure_readable = True
anti_monopoly_guard_checked = True
influence_within_cap = True
next_decision_candidate_changed = True
runtime_decision_finalized = False
runtime_execution_started = False
memory_write_performed = False
output_created = False
runtime_bias_8_0_next_decision_influence_ready = True
```

Verification command:

```bash
python -m weilan.receipts.runtime_bias_next_decision_influence_8_0
python -m weilan.agent_gate
```

Implementation binding:

- Runtime module: `weilan/runtime/bias_next_decision_influence.py`
- Receipt: `weilan/receipts/runtime_bias_next_decision_influence_8_0.py`
- Main gate field: `runtime_bias_8_0_next_decision_influence_ready`

Roadmap mutation note:
8.0 is the only required 8.x implementation slice. 9.x has since verified the
guarded runtime-memory candidate loop downstream from this influence trace; do
not reopen 8.x unless its guard contract changes.

## 9.x Runtime-Memory Minimal Loop

Status: verified.

Goal:
Close the minimal live loop:

```text
runtime decision trace
-> memory write
-> recall
-> bias / activation
-> runtime
-> next decision candidate
```

Entry evidence:

- 8.x verified next-decision candidate influence.
- Runtime pressure influence remains guarded and traceable.

Allowed change:

- A controlled runtime trace may be written to memory.
- Recall may read that same trace back as a derived bias.
- A derived bias may return to runtime and influence only a
  next-decision candidate under guard and cap checks.

Forbidden change:

- Do not use receipt-built sample chains as proof of a live loop.
- Do not let memory override the current frame or force the next frame.
- Do not finalize runtime decisions or start runtime execution.
- Do not create user-facing output.

Completion evidence:

```text
runtime_memory_minimal_loop_ready = True
runtime_memory_9_close_ready = True
runtime_trace_written_to_memory = True
recall_reads_same_trace = True
derived_bias_returns_to_runtime = True
derived_bias_read_by_runtime = True
next_decision_candidate_influenced_by_recall = True
candidate_score_changed = True
receipt_sample_chain_used_as_loop = False
runtime_decision_finalized = False
runtime_execution_started = False
memory_write_performed_again = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.runtime_memory_9_close
python -m weilan.agent_gate
```

Implementation binding:

- Runtime module: `weilan/runtime/memory_trace_write.py` for 9.0.
- Runtime module: `weilan/runtime/memory_loop_influence.py` for 9.3.
- Memory module: `weilan/memory/trace_write.py` for 9.0.
- Memory module: `weilan/memory/trace_recall.py` for 9.1.
- Memory module: `weilan/memory/trace_bias_handoff.py` for 9.2.
- Receipt: `weilan/receipts/runtime_memory_trace_write_9_0.py`.
- Receipt: `weilan/receipts/runtime_memory_same_trace_recall_9_1.py`.
- Receipt: `weilan/receipts/runtime_memory_derived_bias_handoff_9_2.py`.
- Receipt: `weilan/receipts/runtime_memory_loop_influence_9_3.py`.
- Receipt: `weilan/receipts/runtime_memory_9_close.py`.
- Main gate field: `runtime_memory_trace_write_9_0_ready`.
- Main gate field: `runtime_memory_same_trace_recall_9_1_ready`.
- Main gate field: `runtime_memory_derived_bias_handoff_9_2_ready`.
- Main gate field: `runtime_memory_loop_influence_9_3_ready`.
- Main gate field: `runtime_memory_9_close_ready`.

Roadmap mutation note:
9.x is closed at the candidate-influence layer only. It proves a minimal
runtime-memory loop without giving runtime execution, output, external
persistence, corpus, vector, or frontend authority. If persistent storage
becomes necessary later, document whether the persistence is a test fixture,
local store, or real runtime-owned memory before implementation.

### 9.0 Runtime Trace Write

Status: verified.

Goal:
Write the verified 8.0 runtime influence trace into controlled memory for the
first time.

Entry evidence:

- `runtime_bias_8_0_next_decision_influence_ready = True`
- 8.0 influence view is readable as a runtime trace.

Allowed change:

- Create a runtime-owned trace write intent.
- Memory may append one trace record into an internal append-only store.
- `memory_write_performed = True` only for the internal store.

Forbidden change:

- Do not use external persistent storage.
- Do not perform recall.
- Do not return a derived bias to runtime.
- Do not influence a next-decision candidate from recall.
- Do not start runtime execution.
- Do not create output.
- Do not connect corpus, vector, frontend, or external scale machinery.

Completion evidence:

```text
runtime_memory_trace_write_9_0_ready = True
source_runtime_bias_8_0_ready = True
runtime_trace_readable = True
memory_write_candidate_created = True
memory_commit_guard_checked = True
memory_write_performed = True
internal_memory_store_written = True
persistent_external_store_written = False
written_memory_item_source_is_runtime_trace = True
recall_performed = False
derived_bias_returned_to_runtime = False
next_decision_candidate_influenced_by_recall = False
runtime_execution_started = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.runtime_memory_trace_write_9_0
python -m weilan.agent_gate
```

Implementation binding:

- Runtime module: `weilan/runtime/memory_trace_write.py`
- Memory module: `weilan/memory/trace_write.py`
- Receipt: `weilan/receipts/runtime_memory_trace_write_9_0.py`
- Main gate field: `runtime_memory_trace_write_9_0_ready`

Roadmap mutation note:
9.0 is verified. 9.1 may read back the 9.0 written trace but must not yet
return derived bias to runtime or influence a next-decision candidate.

### 9.1 Same Trace Recall

Status: verified.

Goal:
Recall the same runtime trace written by 9.0 using exact
`source_runtime_trace_id` lookup.

Entry evidence:

- `runtime_memory_trace_write_9_0_ready = True`
- 9.0 internal memory store is readable.
- 9.0 written item preserves `source_runtime_trace_id`.

Allowed change:

- Create a same-trace recall query.
- Use exact `source_runtime_trace_id` lookup.
- Create a recalled trace candidate.
- `recall_performed = True`.

Forbidden change:

- Do not return the candidate to runtime.
- Do not create derived bias.
- Do not create a runtime bias handoff.
- Do not influence a next-decision candidate from recall.
- Do not start runtime execution.
- Do not create output.
- Do not read external persistent storage.
- Do not connect corpus, vector, frontend, or external scale machinery.

Completion evidence:

```text
runtime_memory_same_trace_recall_9_1_ready = True
source_runtime_memory_trace_write_9_0_ready = True
written_memory_store_readable = True
recall_query_created = True
recall_guard_checked = True
same_trace_lookup_used = True
recalled_trace_candidate_created = True
recalled_trace_source_matches_written_trace = True
recall_performed = True
candidate_returned_to_runtime = False
derived_bias_created = False
derived_bias_returned_to_runtime = False
runtime_bias_handoff_created = False
next_decision_candidate_influenced_by_recall = False
runtime_execution_started = False
output_created = False
persistent_external_store_read = False
```

Verification command:

```bash
python -m weilan.receipts.runtime_memory_same_trace_recall_9_1
python -m weilan.agent_gate
```

Implementation binding:

- Memory module: `weilan/memory/trace_recall.py`
- Receipt: `weilan/receipts/runtime_memory_same_trace_recall_9_1.py`
- Main gate field: `runtime_memory_same_trace_recall_9_1_ready`

Roadmap mutation note:
9.1 is the recall-only slice. 9.2 packages the recalled trace as a derived bias
handoff, and 9.3 is the first runtime candidate influence from that recalled
bias.

### 9.2 Derived Bias Handoff

Status: verified.

Goal:
Package the 9.1 same-trace recall candidate as a capped derived bias handoff
that a later runtime stage can read.

Entry evidence:

- `runtime_memory_same_trace_recall_9_1_ready = True`
- Same-trace recall candidate is payload-ref-only and source-matched to the
  9.0 written trace.

Allowed change:

- Create a derived bias from the same-trace recall candidate.
- Create a runtime-readable bias handoff envelope.
- Allow the next runtime read of that handoff.

Forbidden change:

- Do not influence a next-decision candidate in 9.2.
- Do not finalize a runtime decision.
- Do not start runtime execution.
- Do not write memory again.
- Do not create output or read external persistent storage.

Completion evidence:

```text
runtime_memory_derived_bias_handoff_9_2_ready = True
source_runtime_memory_same_trace_recall_9_1_ready = True
same_trace_recall_candidate_readable = True
recalled_trace_source_matches_written_trace = True
derived_bias_created = True
derived_bias_source_is_recalled_trace = True
derived_bias_strength_within_cap = True
runtime_bias_handoff_created = True
derived_bias_returned_to_runtime = True
next_runtime_read_allowed = True
next_decision_candidate_influenced_by_recall = False
runtime_decision_finalized = False
runtime_execution_started = False
memory_write_performed_again = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.runtime_memory_derived_bias_handoff_9_2
python -m weilan.agent_gate
```

Implementation binding:

- Memory module: `weilan/memory/trace_bias_handoff.py`
- Receipt: `weilan/receipts/runtime_memory_derived_bias_handoff_9_2.py`
- Main gate field: `runtime_memory_derived_bias_handoff_9_2_ready`

Roadmap mutation note:
9.2 opens runtime-readable derived bias handoff only. 9.3 consumes that handoff
as candidate influence, not as a runtime decision or execution trigger.

### 9.3 Runtime Memory Loop Influence

Status: verified.

Goal:
Let runtime read the 9.2 derived bias handoff and influence a
next-decision candidate from recalled memory for the first time.

Entry evidence:

- `runtime_memory_derived_bias_handoff_9_2_ready = True`
- Derived bias handoff is readable by runtime.

Allowed change:

- Runtime may read the derived bias handoff.
- A baseline next-decision candidate may become a recalled-bias-influenced
  candidate under guard and cap checks.

Forbidden change:

- Do not finalize a runtime decision.
- Do not start runtime execution.
- Do not write memory again.
- Do not create output.
- Do not connect corpus, vector, frontend, or external scale machinery.

Completion evidence:

```text
runtime_memory_loop_influence_9_3_ready = True
source_runtime_memory_derived_bias_handoff_9_2_ready = True
derived_bias_handoff_readable = True
derived_bias_read_by_runtime = True
derived_bias_source_is_recalled_trace = True
derived_bias_strength_within_cap = True
anti_monopoly_guard_checked = True
influence_within_cap = True
baseline_next_decision_candidate_ready = True
loop_influenced_next_decision_candidate_ready = True
next_decision_candidate_influenced_by_recall = True
runtime_decision_finalized = False
runtime_execution_started = False
memory_write_performed_again = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.runtime_memory_loop_influence_9_3
python -m weilan.agent_gate
```

Implementation binding:

- Runtime module: `weilan/runtime/memory_loop_influence.py`
- Receipt: `weilan/receipts/runtime_memory_loop_influence_9_3.py`
- Main gate field: `runtime_memory_loop_influence_9_3_ready`

Roadmap mutation note:
9.3 closes the functional loop at the candidate layer. 9.close aggregates 9.0
through 9.3 into the durable 9.x close evidence.

### 9.close Runtime-Memory Minimal Loop Close

Status: verified.

Goal:
Aggregate 9.0 through 9.3 into one machine-readable close receipt for the
minimal Runtime-Memory loop.

Entry evidence:

- `runtime_memory_trace_write_9_0_ready = True`
- `runtime_memory_same_trace_recall_9_1_ready = True`
- `runtime_memory_derived_bias_handoff_9_2_ready = True`
- `runtime_memory_loop_influence_9_3_ready = True`

Allowed change:

- Verify the object chain from runtime trace write to recalled-bias candidate
  influence.
- Promote the 9.x close field into `weilan.agent_gate`.

Forbidden change:

- Do not add runtime execution or output behavior.
- Do not treat the receipt sample chain as a live runtime loop.
- Do not add external persistence, corpus, vector, frontend, or scale re-entry.

Completion evidence:

```text
runtime_memory_9_close_ready = True
runtime_memory_minimal_loop_ready = True
runtime_trace_written_to_memory = True
recall_reads_same_trace = True
derived_bias_returns_to_runtime = True
derived_bias_read_by_runtime = True
next_decision_candidate_influenced_by_recall = True
candidate_score_changed = True
same_source_trace_preserved_across_loop = True
receipt_sample_chain_used_as_loop = False
runtime_decision_finalized = False
runtime_execution_started = False
memory_write_performed_again = False
persistent_external_store_written = False
persistent_external_store_read = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.runtime_memory_9_close
python -m weilan.agent_gate
```

Implementation binding:

- Receipt: `weilan/receipts/runtime_memory_9_close.py`
- Main gate field: `runtime_memory_9_close_ready`

Roadmap mutation note:
9.x is complete. Next work is 10.x Language-First Percept Frame, still without
output readout, feedback controller, runtime execution, or scale re-entry.

## 10.x Language-First Percept Frame

Status: verified.

Goal:
Create a unified percept frame after the Runtime-Memory loop is stable and
before output readout starts. Language is the first external input slice, but
the frame itself is the general carrying layer for runtime, memory, semantic,
and future output/feedback state.

Entry evidence:

- 9.x verified minimal Runtime-Memory loop.

Allowed change:

- Introduce a frame object that can carry current language input, memory
  activation, semantic state, runtime state, and output residue as slices of
  one frame.
- Route future output and feedback reads through frame slices instead of
  scattered runtime, memory, or semantic objects.

Forbidden change:

- Do not let output read directly from scattered runtime, memory, or semantic
objects once this stage is active.
- Do not treat feedback as an external reward controller.
- Do not start output readout, feedback control, runtime execution, corpus,
  vector, frontend, or external scale machinery.

Completion evidence:

```text
percept_frame_10_close_ready = True
source_percept_frame_output_residue_slice_10_5_ready = True
percept_frame_10_0_ready = True
percept_frame_language_input_slice_10_1_ready = True
percept_frame_memory_activation_slice_10_2_ready = True
percept_frame_semantic_state_slice_10_3_ready = True
percept_frame_runtime_state_slice_10_4_ready = True
percept_frame_output_residue_slice_10_5_ready = True
frame_read_boundary_complete = True
all_required_slices_grounded = True
future_output_must_read_from_frame = True
scattered_runtime_memory_semantic_output_reads_blocked = True
language_input_slice_ready = True
memory_activation_slice_ready = True
semantic_state_slice_ready = True
runtime_state_slice_ready = True
output_residue_slice_ready = True
next_frame_candidate_created = False
output_readout_started = False
shadow_readout_started = False
feedback_controller_started = False
runtime_execution_started = False
output_intent_created = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.percept_frame_10_close
```

Implementation binding:

- Frame module: `weilan/percept_frame/frame.py`.
- Receipts: `weilan/receipts/percept_frame_10_0.py`,
  `weilan/receipts/percept_frame_language_input_10_1.py`,
  `weilan/receipts/percept_frame_memory_activation_10_2.py`,
  `weilan/receipts/percept_frame_semantic_state_10_3.py`,
  `weilan/receipts/percept_frame_runtime_state_10_4.py`,
  `weilan/receipts/percept_frame_output_residue_10_5.py`, and
  `weilan/receipts/percept_frame_10_close.py`.
- Main gate fields: `percept_frame_10_0_ready`,
  `percept_frame_language_input_slice_10_1_ready`,
  `percept_frame_memory_activation_slice_10_2_ready`,
  `percept_frame_semantic_state_slice_10_3_ready`,
  `percept_frame_runtime_state_slice_10_4_ready`,
  `percept_frame_output_residue_slice_10_5_ready`, and
  `percept_frame_10_close_ready`.

Roadmap mutation note:
The stage is language-first, not language-only. Do not open real output,
feedback authority, or scale re-entry from 10.x. 11.x must read through the
closed percept frame instead of scattered runtime, memory, semantic, or output
objects.

### 10.0 Percept Frame Minimum Carrying Layer

Status: verified.

Goal:
Create the minimum language-first percept frame object and guard. The frame
must carry language input, memory activation, semantic state, runtime state,
and output residue as payload-ref-only slices in one current frame.

Entry evidence:

- `runtime_memory_9_close_ready = True`
- `runtime_memory_minimal_loop_ready = True`

Allowed change:

- Create `PerceptFrameSlice`, `PerceptFrame`, `PerceptFrameGuard`, and
  `PerceptFrameView`.
- Carry five required slices in one frame:
  `language_input_slice`, `memory_activation_slice`, `semantic_state_slice`,
  `runtime_state_slice`, and `output_residue_slice`.
- Preserve current-frame participation and competition loop state.

Forbidden change:

- Do not create a next-frame candidate.
- Do not start output readout.
- Do not start feedback control.
- Do not finalize a runtime decision.
- Do not start runtime execution.
- Do not write memory.
- Do not create output or output intent.
- Do not connect corpus, vector, frontend, or external scale machinery.

Completion evidence:

```text
percept_frame_10_0_ready = True
source_runtime_memory_9_close_ready = True
source_runtime_memory_minimal_loop_ready = True
percept_frame_created = True
language_first = True
language_input_slice_ready = True
memory_activation_slice_ready = True
semantic_state_slice_ready = True
runtime_state_slice_ready = True
output_residue_slice_ready = True
all_slices_payload_ref_only = True
frame_guard_checked = True
current_frame_participation_preserved = True
memory_activation_within_budget = True
competition_loop_preserved = True
memory_bias_blocks_current_frame = False
memory_bias_forces_next_frame = False
next_frame_candidate_created = False
output_readout_started = False
feedback_controller_started = False
runtime_decision_finalized = False
runtime_execution_started = False
memory_write_performed = False
output_intent_created = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.percept_frame_10_0
python -m weilan.agent_gate
```

Implementation binding:

- Frame module: `weilan/percept_frame/frame.py`
- Receipt: `weilan/receipts/percept_frame_10_0.py`
- Main gate field: `percept_frame_10_0_ready`

Roadmap mutation note:
10.0 is a carrying-layer proof only. Next work is 10.1 Language Input Slice
Grounding; it may deepen how current language input becomes a frame slice, but
must not create a next-frame candidate or output readout.

### 10.1 Language Input Slice Grounding

Status: verified.

Goal:
Ground the current language input as a frame-local difference slice without
treating it as an external command or output request.

Entry evidence:

- `percept_frame_10_0_ready = True`

Allowed change:

- Refine the language input slice shape and source trace.
- Preserve payload-ref-only frame carriage.
- Keep the slice in the current frame rather than letting it force the next
  frame.

Forbidden change:

- Do not create a next-frame candidate.
- Do not start output readout.
- Do not start feedback control.
- Do not finalize runtime decisions or start runtime execution.
- Do not create output or output intent.

Completion evidence:

```text
percept_frame_language_input_slice_10_1_ready = True
source_percept_frame_10_0_ready = True
language_input_grounded_as_current_frame_difference = True
language_input_treated_as_external_command = False
language_input_forces_next_frame = False
next_frame_candidate_created = False
output_readout_started = False
runtime_execution_started = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.percept_frame_language_input_10_1
python -m weilan.agent_gate
```

Implementation binding:

- Frame module: `weilan/percept_frame/frame.py`
- Receipt: `weilan/receipts/percept_frame_language_input_10_1.py`
- Main gate field: `percept_frame_language_input_slice_10_1_ready`

Roadmap mutation note:
If 10.1 needs a real chat-text fixture, keep it as a payload reference or bounded
literal sample and document that it is not runtime output authority.

### 10.2 Memory Activation Slice Grounding

Status: verified.

Goal:
Ground memory activation as a frame-local historical trace without treating it
as an external database value, external controller, language override, or
next-frame forcing signal.

Entry evidence:

- `percept_frame_language_input_slice_10_1_ready = True`

Completion evidence:

```text
percept_frame_memory_activation_slice_10_2_ready = True
source_percept_frame_language_input_slice_10_1_ready = True
memory_activation_grounded_as_frame_history_trace = True
memory_activation_payload_ref_only = True
memory_activation_source_runtime_trace_preserved = True
memory_activation_within_budget = True
memory_activation_treated_as_external_database_value = False
memory_activation_treated_as_external_controller = False
memory_activation_overrides_language_input = False
memory_activation_forces_next_frame = False
output_readout_started = False
runtime_execution_started = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.percept_frame_memory_activation_10_2
python -m weilan.agent_gate
```

Implementation binding:

- Frame module: `weilan/percept_frame/frame.py`
- Receipt: `weilan/receipts/percept_frame_memory_activation_10_2.py`
- Main gate field: `percept_frame_memory_activation_slice_10_2_ready`

### 10.3 Semantic State Slice Grounding

Status: verified.

Goal:
Ground semantic state as frame-local semantic context without treating it as an
external truth source, corpus read, vector result, runtime decision, or override
of language or memory activation.

Entry evidence:

- `percept_frame_memory_activation_slice_10_2_ready = True`

Completion evidence:

```text
percept_frame_semantic_state_slice_10_3_ready = True
source_percept_frame_memory_activation_slice_10_2_ready = True
semantic_state_grounded_as_frame_semantic_context = True
semantic_state_payload_ref_only = True
semantic_state_source_ref_preserved = True
semantic_state_treated_as_external_truth = False
semantic_state_treated_as_corpus_read = False
semantic_state_treated_as_vector_result = False
semantic_state_treated_as_runtime_decision = False
semantic_state_forces_next_frame = False
output_readout_started = False
runtime_execution_started = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.percept_frame_semantic_state_10_3
python -m weilan.agent_gate
```

Implementation binding:

- Frame module: `weilan/percept_frame/frame.py`
- Receipt: `weilan/receipts/percept_frame_semantic_state_10_3.py`
- Main gate field: `percept_frame_semantic_state_slice_10_3_ready`

### 10.4 Runtime State Slice Grounding

Status: verified.

Goal:
Ground runtime state as a frame-local runtime candidate trace without creating,
changing, advancing, or finalizing a runtime decision candidate.

Entry evidence:

- `percept_frame_semantic_state_slice_10_3_ready = True`

Completion evidence:

```text
percept_frame_runtime_state_slice_10_4_ready = True
source_percept_frame_semantic_state_slice_10_3_ready = True
runtime_state_grounded_as_frame_runtime_candidate_trace = True
runtime_state_payload_ref_only = True
runtime_state_source_runtime_trace_preserved = True
runtime_state_treated_as_runtime_decision = False
runtime_state_treated_as_execution_instruction = False
runtime_state_treated_as_output_intent = False
runtime_state_changes_next_decision_candidate = False
runtime_state_creates_next_frame_candidate = False
output_readout_started = False
runtime_execution_started = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.percept_frame_runtime_state_10_4
python -m weilan.agent_gate
```

Implementation binding:

- Frame module: `weilan/percept_frame/frame.py`
- Receipt: `weilan/receipts/percept_frame_runtime_state_10_4.py`
- Main gate field: `percept_frame_runtime_state_slice_10_4_ready`

### 10.5 Output Residue Slice Grounding

Status: verified.

Goal:
Ground output residue as an empty frame residue boundary. This proves the
current frame has no prior output and does not start output readout, shadow
readout, feedback, output intent, or real output.

Entry evidence:

- `percept_frame_runtime_state_slice_10_4_ready = True`

Completion evidence:

```text
percept_frame_output_residue_slice_10_5_ready = True
source_percept_frame_runtime_state_slice_10_4_ready = True
output_residue_grounded_as_empty_frame_residue = True
output_residue_marks_no_prior_output = True
output_residue_treated_as_output_readout = False
output_residue_treated_as_shadow_readout = False
output_residue_treated_as_output_intent = False
output_residue_treated_as_real_output = False
output_residue_requests_output = False
output_residue_consumes_runtime_candidate = False
output_residue_opens_feedback = False
output_readout_started = False
shadow_readout_started = False
output_intent_created = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.percept_frame_output_residue_10_5
python -m weilan.agent_gate
```

Implementation binding:

- Frame module: `weilan/percept_frame/frame.py`
- Receipt: `weilan/receipts/percept_frame_output_residue_10_5.py`
- Main gate field: `percept_frame_output_residue_slice_10_5_ready`

### 10.close Percept Frame Read Boundary

Status: verified.

Goal:
Close the 10.0-10.5 percept-frame chain as one read boundary for 11.x output
shadow work. All future output and feedback reads must enter through the
verified frame boundary.

Entry evidence:

- `percept_frame_output_residue_slice_10_5_ready = True`

Completion evidence:

```text
percept_frame_10_close_ready = True
frame_read_boundary_complete = True
all_required_slices_grounded = True
future_output_must_read_from_frame = True
scattered_runtime_memory_semantic_output_reads_blocked = True
next_frame_candidate_created = False
output_readout_started = False
shadow_readout_started = False
output_intent_created = False
output_created = False
```

Verification command:

```bash
python -m weilan.receipts.percept_frame_10_close
python -m weilan.agent_gate
```

Implementation binding:

- Close receipt: `weilan/receipts/percept_frame_10_close.py`
- Main gate field: `percept_frame_10_close_ready`

## 11.x Output Readout Shadow

Status: verified.

Goal:
Read an output shadow from the closed percept frame without opening real output
authority.

Entry evidence:

- `percept_frame_10_close_ready = True`
- 10.x verified language-first percept frame.

Allowed change:

- Create a shadow readout object from verified frame slices.
- Record trace evidence for what the output would have read.

Forbidden change:

- Do not produce real user-facing output as a runtime side effect.
- Do not bypass frame slices by reading directly from memory bias or runtime
  decision internals.
- Do not create output intent, start runtime execution, write memory, start
  feedback control, or connect corpus, vector, frontend, or scale machinery.

Completion evidence:

```text
output_readout_shadow_ready = True
output_readout_shadow_11_close_ready = True
source_percept_frame_10_close_ready = True
frame_read_boundary_complete = True
all_required_slices_grounded = True
future_output_must_read_from_frame = True
scattered_runtime_memory_semantic_output_reads_blocked = True
readout_source_is_frame = True
output_shadow_readout_created = True
shadow_trace_evidence_recorded = True
all_shadow_reads_payload_ref_only = True
language_input_shadow_read = True
memory_activation_shadow_read = True
semantic_state_shadow_read = True
runtime_state_shadow_read = True
output_residue_shadow_read = True
scattered_runtime_read_used = False
scattered_memory_read_used = False
scattered_semantic_read_used = False
scattered_output_read_used = False
output_readout_started = False
shadow_readout_started = True
feedback_controller_started = False
memory_write_performed = False
output_intent_created = False
real_output_created = False
output_created = False
runtime_execution_started = False
corpus_loaded = False
vector_connected = False
frontend_started = False
```

Verification command:

```bash
python -m weilan.receipts.output_readout_shadow_11_close
python -m weilan.agent_gate
```

Implementation binding:

- Output module: `weilan/output/readout_shadow.py`.
- Receipt: `weilan/receipts/output_readout_shadow_11_close.py`.
- Main gate field: `output_readout_shadow_11_close_ready`.

Roadmap mutation note:
11.x is closed as frame-sourced shadow readout only. If output needs multiple
forms, keep all forms as shadow readouts until 13.x creates a guarded output
intent. Real output remains blocked until 14.x.

## 12.x Feedback Shadow

Status: verified.

Goal:
Return feedback as a next-frame slice or light readiness perturbation without
letting feedback take over selection. Feedback shadow must prove that feedback
can become a guarded next-round perturbation candidate, not merely a field
attached to output evidence.

Entry evidence:

- `output_readout_shadow_11_close_ready = True`
- 11.x verified output readout shadow.

Allowed change:

- Represent feedback as a frame slice or readiness perturbation candidate.
- Record trace evidence for the feedback path.
- Bind feedback to the verified frame and shadow readout evidence.
- Target the next-frame candidate layer without changing the current runtime
  decision.

Forbidden change:

- Do not implement feedback as an external reward function that directly
  overrides competition.
- Do not let feedback directly finalize a runtime decision, create output
  intent, create real output, write memory, or bypass frame/shadow boundaries.

Completion evidence:

```text
feedback_shadow_ready = True
feedback_shadow_12_close_ready = True
source_output_readout_shadow_11_close_ready = True
source_output_readout_shadow_ready = True
feedback_source_is_shadow_readout = True
feedback_source_is_frame = True
feedback_as_frame_slice = True
feedback_payload_ref_only = True
shadow_trace_evidence_recorded = True
feedback_readiness_perturbation_candidate_created = True
feedback_targets_next_frame_candidate_layer = True
perturbation_within_cap = True
feedback_changes_current_runtime_candidate = False
feedback_overrides_competition = False
next_frame_candidate_created = False
feedback_controller_started = False
memory_write_performed = False
output_intent_created = False
real_output_created = False
runtime_execution_started = False
output_created = False
corpus_loaded = False
vector_connected = False
frontend_started = False
```

Verification command:

```bash
python -m weilan.receipts.feedback_shadow_12_close
python -m weilan.agent_gate
```

Implementation binding:

- Feedback module: `weilan/feedback/shadow.py`.
- Receipt: `weilan/receipts/feedback_shadow_12_close.py`.
- Main gate field: `feedback_shadow_12_close_ready`.

Roadmap mutation note:
If feedback semantics need theory revision, mark this stage blocked before
changing output authority. Feedback shadow is not complete if it only records a
field; it must create machine evidence for a guarded next-round perturbation
candidate while keeping competition authority closed.

## 13.x Runtime Decision / Output Intent Gate

Status: verified.

Goal:
Create the guarded commit boundary between shadow readout and real output by
turning frame-sourced shadow evidence into an output intent. This stage opens
intent creation only, not real output side effects. The intent must bind to
verified WIR operator and guard evidence so runtime does not create a bare
intent outside the structure authority layer.

Entry evidence:

- 10.x verified language-first percept frame.
- 11.x verified output readout shadow.
- `feedback_shadow_12_close_ready = True`
- 12.x verified feedback shadow.

Allowed change:

- Create a guarded `OutputIntent` or equivalent runtime decision intent.
- Bind the intent to frame slices, shadow readout evidence, feedback shadow
  evidence, and guard trace.
- Bind the intent to verified WIR operator, event, and guard references.

Forbidden change:

- Do not create real user-facing output.
- Do not start runtime execution.
- Do not let the intent read directly from memory, runtime, or semantic objects
  outside the frame.
- Do not allow runtime to create an output intent without verified WIR
  operator/guard authority.

Completion evidence:

```text
runtime_decision_output_intent_gate_ready = True
source_percept_frame_10_close_ready = True
source_output_readout_shadow_11_close_ready = True
source_output_readout_shadow_ready = True
source_feedback_shadow_12_close_ready = True
source_feedback_shadow_ready = True
output_intent_created_under_gate = True
output_intent_created = True
intent_source_is_frame = True
intent_source_is_shadow_readout = True
intent_source_is_feedback_shadow = True
intent_source_is_wir_operator = True
intent_source_wir_guard_refs_present = True
intent_source_wir_event_refs_present = True
operator_authority_verified = True
wir_state_structurally_valid = True
wir_reference_closure_valid = True
wir_guard_contracts_passed = True
intent_guard_trace_ready = True
runtime_direct_intent_without_wir = False
runtime_decision_finalized = False
real_output_created = False
runtime_execution_started = False
```

Verification command:

```bash
python -m weilan.receipts.runtime_decision_output_intent_gate_13_close
```

Implementation binding:

- Output intent module: `weilan/output/intent_gate.py`.
- Receipt: `weilan/receipts/runtime_decision_output_intent_gate_13_close.py`.
- Main gate field: `runtime_decision_output_intent_gate_ready`.

Roadmap mutation note:
13.x prevents 14.x from bundling decision commitment and output side effects
into one jump. Any broadening of intent authority must be reflected as a new
guarded sub-stage before real output. This stage also starts hardening the
WIR-runtime binding: WIR operators still do not own runtime execution here, but
output intent authority must already be sourced from verified WIR
operator/guard evidence.

## 14.x Real Output Gate

Status: verified.

Goal:
Open real output only after frame, shadow output, feedback shadow, and guarded
output intent are verified. This is the first controlled internal real output
artifact stage, and it must stay traceable to WIR-authorized intent evidence.

Entry evidence:

- 10.x verified language-first percept frame.
- 11.x verified output readout shadow.
- 12.x verified feedback shadow.
- `runtime_decision_output_intent_gate_ready = True`
- 13.x verified runtime decision / output intent gate.

Allowed change:

- A guarded output gate may create real output from a verified output intent.
- Output must remain traceable to frame slices, intent evidence, and guard
  trace.
- Output must retain WIR operator/event/guard authority refs from 13.x.

Forbidden change:

- Do not allow output without frame, intent, guard, and trace evidence.
- Do not allow runtime to create real output directly.
- Do not finalize runtime decisions or start runtime execution.
- Do not capture feedback or start feedback control.
- Do not reconnect corpus, vector, frontend, or external scale machinery.

Completion evidence:

```text
real_output_gate_ready = True
source_percept_frame_10_close_ready = True
source_output_readout_shadow_11_close_ready = True
source_output_readout_shadow_ready = True
source_feedback_shadow_12_close_ready = True
source_feedback_shadow_ready = True
source_runtime_decision_output_intent_gate_ready = True
frame_guard_trace_ready = True
real_output_source_is_wir_authorized_intent = True
real_output_created_under_gate = True
real_output_created = True
output_created = True
runtime_direct_output_without_intent = False
runtime_decision_finalized = False
runtime_execution_started = False
memory_write_performed = False
feedback_controller_started = False
feedback_captured = False
corpus_loaded = False
vector_connected = False
frontend_started = False
scale_reentry_started = False
```

Verification command:

```bash
python -m weilan.receipts.real_output_gate_14_close
python -m weilan.agent_gate
```

Implementation binding:

- Output gate module: `weilan/output/real_output_gate.py`.
- Receipt: `weilan/receipts/real_output_gate_14_close.py`.
- Main gate field: `real_output_gate_ready`.

Roadmap mutation note:
Real output is opened only as a controlled internal artifact. Any broadening of
output authority must stay behind frame, intent, WIR, and guard evidence.

## 15.x Closed Loop Effect Proof

Status: verified.

Goal:
Prove the first real closed-loop effect before any corpus, vector, or scale
re-entry. The loop must show that real output and feedback return to alter a
later frame or candidate path, instead of only producing a transcript or
receipt. The feedback return path must remain WIR/frame/guard sourced.

Entry evidence:

- 14.x verified real output gate.
- `real_output_gate_ready = True`
- 13.x verified output intent includes WIR operator/guard authority evidence.

Allowed change:

- Capture feedback from a guarded real output path.
- Carry feedback into the next verified frame boundary.
- Show a next-round candidate, recall, competition, or output-shadow path
  differs from a baseline because of the feedback.
- Preserve WIR refs for output, feedback, next-frame entry, and candidate diff.

Forbidden change:

- Do not connect corpus, vector, frontend, or external scale machinery.
- Do not treat a changed field as enough without showing a downstream candidate
  or frame effect.
- Do not let feedback override competition directly.

Completion evidence:

```text
closed_loop_effect_ready = True
source_real_output_gate_ready = True
real_output_created_under_gate = True
feedback_captured_from_real_output = True
feedback_enters_next_frame = True
next_round_candidate_layer_changed = True
next_round_differs_from_baseline = True
feedback_return_source_is_wir_authorized_output = True
feedback_return_enters_verified_frame = True
next_round_wir_diff_created = True
feedback_overrides_competition = False
corpus_loaded = False
vector_connected = False
scale_reentry_started = False
```

Verification command:

```bash
python -m weilan.receipts.closed_loop_effect_15_close
python -m weilan.agent_gate
```

Implementation binding:

- Closed loop effect module: `weilan/feedback/closed_loop_effect.py`.
- Receipt: `weilan/receipts/closed_loop_effect_15_close.py`.
- Main gate field: `closed_loop_effect_ready`.

Roadmap mutation note:
15.x proves the first real closed-loop effect at candidate layer only. Feedback
capture is open only from verified 14.x output, and the return path creates a
WIR-verified next-round candidate diff without starting feedback control,
runtime execution, memory update, or external scale.

## 16.x WIR Incremental Operator Runtime Base

Status: verified.

Goal:
Create the first WIR operator-driven incremental runtime path before corpus,
vector, or scale re-entry. The first path should be
memory replay / short-family-slow-attractor update, because WIR.md names this
as the priority WIR-runtime pressure point and it can prove local update without
opening external content authority.

Entry evidence:

- 15.x verified closed loop effect proof.
- `closed_loop_effect_ready = True`
- 13.x verified output intent includes WIR operator/guard authority evidence.
- WIR state and dump verifier remain available through `weilan.receipts.wir_kernel`.

Allowed change:

- Add a WIR operator for one bounded incremental update path.
- Read verified WIR state/dump and produce a local WIR diff.
- Avoid the old full replay path for the selected memory update slice.
- Verify updated state/dump and structural counts.

Forbidden change:

- Do not connect corpus, vector, frontend, or external scale machinery.
- Do not allow self-modification or automatic code rewrites.
- Do not make WIR the full runtime execution owner in this stage.
- Do not update memory through an unverified non-WIR replay path.

Completion evidence:

```text
wir_incremental_operator_runtime_base_ready = True
source_closed_loop_effect_ready = True
memory_incremental_update_ready = True
short_family_slow_attractor_update_created = True
wir_operator_reads_verified_state = True
wir_state_diff_created = True
local_incremental_update_used = True
full_replay_avoided = True
dump_verifier_passed = True
object_count_not_drifted = True
raw_text_leak = False
runtime_execution_unbounded = False
feedback_controller_started = False
memory_non_wir_update_used = False
corpus_loaded = False
vector_connected = False
frontend_started = False
scale_reentry_started = False
self_modification_performed = False
```

Verification command:

```bash
python -m weilan.receipts.wir_incremental_operator_runtime_16_close
python -m weilan.agent_gate
```

Implementation binding:

- WIR operator runtime module: `weilan/wir/incremental_operator_runtime.py`.
- Memory incremental update module: `weilan/memory/incremental_update.py`.
- Receipt: `weilan/receipts/wir_incremental_operator_runtime_16_close.py`.
- Main gate field: `wir_incremental_operator_runtime_base_ready`.

Roadmap mutation note:
16.x intentionally delays corpus/vector/scale re-entry. It proves WIR can own
one bounded short/family/slow/attractor local incremental update path from
verified 15.x evidence before any external content pressure is allowed back
into the system.

## 17.x WIR Coverage Expansion / Ingress Boundary

Status: verified.

Goal:
Expand WIR coverage to the boundaries that external corpus/vector input will
later use, without connecting real corpus or vector sources yet. This stage
defines how feedback-to-next-frame, semantic attractor/export, corpus ingress,
and vector evidence must enter as WIR/frame guarded structure.

Entry evidence:

- 16.x verified WIR incremental operator runtime base.
- `wir_incremental_operator_runtime_base_ready = True`
- 15.x verified closed loop effect proof.

17.0 substage:

Status: verified.

Goal:
Package verified 15.x feedback-return WIR refs and verified 16.x incremental
operator WIR refs as a single WIR coverage-expansion source entry. This is the
construction permit for later 17.x boundary definitions; it must not define
those boundaries itself.

Completion evidence:

```text
wir_coverage_expansion_17_0_ready = True
source_closed_loop_effect_ready = True
source_wir_incremental_operator_runtime_base_ready = True
source_feedback_return_wir_refs_present = True
source_incremental_operator_wir_refs_present = True
source_wir_state_verified = True
source_frame_boundary_verified = True
coverage_expansion_source_bundle_ready = True
source_entry_wir_state_verified = True
entry_wir_dump_verifier_passed = True
boundary_definitions_started = False
feedback_to_next_frame_boundary_defined = False
semantic_attractor_export_boundary_defined = False
corpus_ingress_wir_boundary_defined = False
vector_score_bounded_as_evidence = False
corpus_loaded = False
vector_connected = False
feedback_controller_started = False
runtime_execution_started = False
output_intent_created = False
real_output_created = False
self_modification_performed = False
```

Verification command:

```bash
python -m weilan.receipts.wir_coverage_expansion_17_0
```

17.1 substage:

Status: verified.

Goal:
Define the feedback-to-next-frame WIR boundary from the verified 17.0 source
entry. This lifts the 15.x feedback return into reusable WIR boundary structure
without starting a feedback controller, mutating the current runtime candidate,
or creating output.

Completion evidence:

```text
wir_coverage_expansion_17_1_ready = True
source_wir_coverage_expansion_17_0_ready = True
feedback_return_source_is_wir_authorized = True
feedback_return_enters_verified_frame = True
feedback_payload_ref_only = True
feedback_to_next_frame_wir_boundary_defined = True
next_frame_feedback_slice_boundary_defined = True
next_round_candidate_pressure_boundary_defined = True
feedback_boundary_wir_state_verified = True
feedback_boundary_dump_verifier_passed = True
semantic_attractor_export_boundary_defined = False
corpus_ingress_wir_boundary_defined = False
vector_score_bounded_as_evidence = False
external_content_bypasses_frame_guard = False
feedback_controller_started = False
current_runtime_candidate_changed = False
runtime_execution_started = False
memory_write_performed = False
output_intent_created = False
real_output_created = False
corpus_loaded = False
vector_connected = False
self_modification_performed = False
```

Verification command:

```bash
python -m weilan.receipts.wir_coverage_expansion_17_1
```

17.2 substage:

Status: verified.

Goal:
Define semantic attractor/export WIR boundaries from verified 17.1 evidence.
This keeps semantic export as structure, not external truth, corpus read,
vector result, runtime decision, output intent, real output, memory mutation,
or self-modification.

Completion evidence:

```text
wir_coverage_expansion_17_2_ready = True
source_wir_coverage_expansion_17_1_ready = True
feedback_to_next_frame_wir_boundary_defined = True
semantic_attractor_export_wir_boundary_defined = True
semantic_attractor_boundary_defined = True
semantic_export_boundary_defined = True
semantic_export_frame_slice_boundary_defined = True
semantic_export_pressure_boundary_defined = True
semantic_boundary_wir_state_verified = True
semantic_boundary_dump_verifier_passed = True
semantic_boundary_state_object_count = 5
semantic_boundary_state_relation_count = 4
corpus_ingress_wir_boundary_defined = False
vector_score_bounded_as_evidence = False
external_content_bypasses_frame_guard = False
semantic_export_treated_as_external_truth = False
semantic_export_reads_corpus = False
semantic_export_reads_vector = False
semantic_export_creates_runtime_decision = False
semantic_export_creates_output_intent = False
semantic_export_creates_real_output = False
semantic_memory_mutated = False
corpus_loaded = False
vector_connected = False
runtime_execution_started = False
self_modification_performed = False
```

Verification command:

```bash
python -m weilan.receipts.wir_coverage_expansion_17_2
```

17.3 substage:

Status: verified.

Goal:

Define corpus ingress WIR boundary objects from verified 17.2 evidence without
loading real corpus, accepting external text as truth, or bypassing verified
frame slices.

Allowed change:

- Define corpus ingress boundary objects without loading real corpus.
- Define vector score as bounded evidence/pressure, not as direct control.

Forbidden change:

- Do not load corpus or connect vector stores.
- Do not allow external content to bypass verified frame slices.
- Do not let retrieval create runtime decisions, output intent, or real output.
- Do not start self-modification.

Completion evidence:

```text
wir_coverage_expansion_17_3_ready = True
source_wir_coverage_expansion_17_2_ready = True
feedback_to_next_frame_wir_boundary_defined = True
semantic_attractor_export_wir_boundary_defined = True
corpus_ingress_wir_boundary_defined = True
corpus_payload_ref_only = True
corpus_enters_verified_frame_slice = True
corpus_ingress_wir_state_verified = True
corpus_ingress_dump_verifier_passed = True
vector_score_bounded_as_evidence = False
external_content_bypasses_frame_guard = False
corpus_loaded = False
vector_connected = False
raw_corpus_text_materialized = False
retrieval_started = False
runtime_decision_created = False
output_intent_created = False
real_output_created = False
memory_write_performed = False
semantic_memory_mutated = False
runtime_execution_started = False
self_modification_performed = False
```

Verification command:

```bash
python -m weilan.receipts.wir_coverage_expansion_17_3
```

17.4 substage:

Status: verified.

Goal:

Define vector score as bounded evidence/pressure from verified 17.3 evidence,
without connecting a real vector store or letting retrieval directly control
runtime/output.

Completion evidence:

```text
wir_coverage_expansion_17_4_ready = True
source_wir_coverage_expansion_17_3_ready = True
corpus_ingress_wir_boundary_defined = True
vector_evidence_wir_boundary_defined = True
vector_score_bounded_as_evidence = True
vector_score_ref_only = True
vector_score_enters_verified_frame_slice = True
vector_score_projects_to_bounded_pressure = True
vector_evidence_wir_state_verified = True
vector_evidence_dump_verifier_passed = True
external_content_bypasses_frame_guard = False
vector_score_treated_as_truth = False
vector_score_value_materialized = False
corpus_loaded = False
vector_connected = False
retrieval_started = False
vector_score_creates_runtime_decision = False
vector_score_creates_output_intent = False
vector_score_creates_real_output = False
memory_write_performed = False
semantic_memory_mutated = False
runtime_execution_started = False
self_modification_performed = False
```

Verification command:

```bash
python -m weilan.receipts.wir_coverage_expansion_17_4
```

17.close substage:

Status: verified.

Goal:
Package 17.0-17.4 as the verified WIR coverage expansion / ingress boundary
and promote the close field into `weilan.agent_gate`.

Completion evidence:

```text
wir_coverage_expansion_17_close_ready = True
wir_coverage_expansion_17_0_ready = True
wir_coverage_expansion_17_1_ready = True
wir_coverage_expansion_17_2_ready = True
wir_coverage_expansion_17_3_ready = True
wir_coverage_expansion_17_4_ready = True
source_closed_loop_effect_ready = True
source_wir_incremental_operator_runtime_base_ready = True
feedback_to_next_frame_wir_boundary_defined = True
semantic_attractor_export_wir_boundary_defined = True
corpus_ingress_wir_boundary_defined = True
vector_evidence_wir_boundary_defined = True
vector_score_bounded_as_evidence = True
total_wir_state_object_count = 23
expected_total_wir_state_object_count = 23
total_wir_state_relation_count = 18
expected_total_wir_state_relation_count = 18
all_wir_states_verified = True
all_dump_verifiers_passed = True
all_operator_refs_present = True
external_content_bypasses_frame_guard = False
corpus_loaded = False
vector_connected = False
retrieval_started = False
runtime_execution_started = False
output_intent_created_by_17x = False
real_output_created_by_17x = False
memory_write_performed = False
semantic_memory_mutated = False
frontend_started = False
scale_reentry_started = False
self_modification_performed = False
```

Verification command:

```bash
python -m weilan.receipts.wir_coverage_expansion_17_0
python -m weilan.receipts.wir_coverage_expansion_17_1
python -m weilan.receipts.wir_coverage_expansion_17_2
python -m weilan.receipts.wir_coverage_expansion_17_3
python -m weilan.receipts.wir_coverage_expansion_17_4
python -m weilan.receipts.wir_coverage_expansion_17_close
python -m weilan.agent_gate
```

Implementation binding:

- WIR coverage source-entry module: `weilan/wir/coverage_expansion.py`.
- 17.0 receipt: `weilan/receipts/wir_coverage_expansion_17_0.py`.
- 17.1 receipt: `weilan/receipts/wir_coverage_expansion_17_1.py`.
- 17.2 receipt: `weilan/receipts/wir_coverage_expansion_17_2.py`.
- 17.3 receipt: `weilan/receipts/wir_coverage_expansion_17_3.py`.
- 17.4 receipt: `weilan/receipts/wir_coverage_expansion_17_4.py`.
- 17.close receipt: `weilan/receipts/wir_coverage_expansion_17_close.py`.
- Main gate field: `wir_coverage_expansion_17_close_ready`.

Roadmap mutation note:
17.0 is verified as the source-entry substage, 17.1 is verified as the
feedback-to-next-frame boundary substage, 17.2 is verified as the semantic
attractor/export boundary substage, 17.3 is verified as the corpus ingress WIR
boundary, 17.4 is verified as the vector score bounded evidence boundary, and
17.close is promoted into the main gate. 18.x is now the next stage and may
connect real corpus/vector/scale machinery only through these verified
WIR/frame/evidence boundaries.

## 18.x Frame-Safe Language Observation to Kernel

Status: planned.

Goal:
Build the first end-to-end path that starts from current text as primitive
language sensation, places it into a planned SensationFrame, records library/tool
outputs as observation evidence, admits those observations through WIR, converts
them into language-derived carriers, runs them through kernel dynamics, and
produces a WIR-verified semantic deposition proposal.

This stage begins with frame repositioning:

1. Current 10.x PerceptFrame is useful and should not be deleted or renamed in code.
2. Current 10.x PerceptFrame should be documented as a verified working-frame /
   read-boundary layer, not the primitive sensation frame.
3. The primitive frame concept should be called SensationFrame.
4. In the current text-only stage, SensationFrame contains only the current
   language/text sensation, not tokenizer output, embedding output, retrieval
   output, parser output, memory activation, semantic state, runtime state, or
   output residue.
5. Library outputs are observation evidence, not sensation itself.
6. The 18.x chain should start with frame repositioning:
   current text sensation -> SensationFrame -> LanguageObservationBundle -> WIR
   language ingress -> language-derived carriers -> kernel run -> semantic
   deposition proposal -> runtime scheduler seed -> 18.close.
7. This is planning and module positioning, not verified current state.

This stage is one large version with several small subversions. The close target
is not "connect a library" by itself. The close target is the verified chain:

```text
current text sensation
-> SensationFrame
-> LanguageObservationBundle
-> WIR language ingress
-> language-derived Carrier set
-> kernel competition / collapse / trace / regroup
-> WIR-verified semantic deposition proposal
-> memory candidate
```

Entry evidence:

17.x verified WIR coverage expansion / ingress boundary.
16.x verified WIR incremental operator runtime base.
15.x verified closed-loop effect proof.
10.x verified PerceptFrame read boundary exists and remains the working-frame/
read-boundary layer.
18.x must reposition frame semantics before connecting language libraries.
Current audit item A9 identifies the missing language/LLM-to-kernel chain; frame
repositioning clarifies that libraries observe sensation rather than becoming
sensation.

Allowed change:

External language tools may provide observation data only.
Tokenizer output may become payload-ref-only token/span/offset evidence.
Embedding output may become bounded vector evidence or pressure.
Retrieval output may become candidate corpus evidence.
WIR may admit language observation objects.
A carrier builder may create language-derived carriers from verified WIR ingress.
Kernel may run competition/collapse/trace/regroup over those carriers.
A semantic deposition proposal may be created only from kernel evidence.
Runtime may begin as a scheduler seed for verified WIR operators.
Define planned SensationFrame and SensationQuantum contracts.
Represent current text as language sensation before library observation.
Project SensationFrame language sensation into the existing 10.x PerceptFrame
language input slice for compatibility.
Preserve existing 10.x PerceptFrame as WorkingFrame / ReadBoundaryFrame.

Forbidden change:

Do not let LLM labels create semantic bindings.
Do not let embedding similarity create semantic identity.
Do not let retrieval results directly create runtime decisions, output intent,
real output, memory writes, or semantic attractors.
Do not let language ingress bypass WIR admission.
Do not create semantic binding proposals without kernel trace/regroup evidence.
Do not write stable semantic memory directly from LLM output, parser output,
vector score, retrieval result, or raw corpus text.
Do not connect real libraries before the mock observation-to-kernel chain is
implemented and verified.
Do not treat tokenizer output, embedding output, retrieval output, parser output,
or LLM output as primitive sensation.
Do not rename or break existing 10.x PerceptFrame code paths in planning.
Do not treat existing 10.x PerceptFrame as the primitive sensation layer.
Do not update WEILAN_STATE.md until implementation, receipts, and gates exist.

Completion evidence:

frame_safe_language_observation_to_kernel_18_close_ready = True
sensation_frame_contract_defined = True
text_enters_as_language_sensation = True
sensation_frame_language_only_before_multisensor = True
library_output_enters_sensation_frame = False
library_output_is_observation_evidence = True
existing_percept_frame_10x_repositioned_as_working_frame = True
sensation_frame_projects_to_working_frame_language_slice = True
existing_10x_read_boundary_compat_preserved = True
language_observation_bundle_ready = True
wir_language_ingress_ready = True
language_derived_carrier_builder_ready = True
language_carriers_enter_kernel = True
kernel_trace_from_language_carriers_created = True
kernel_regroup_or_next_competition_evidence_created = True
semantic_deposition_proposal_ready = True
semantic_deposition_requires_kernel_trace = True
semantic_binding_without_kernel_trace_blocked = True
memory_receives_only_wir_verified_deposition_candidate = True
runtime_schedules_verified_wir_operator = True
llm_label_creates_semantic_binding = False
embedding_score_creates_semantic_identity = False
retrieval_result_creates_runtime_decision = False
single_trace_creates_stable_attractor = False
runtime_direct_llm_call_blocked = True
runtime_direct_memory_write_blocked = True

Verification command:

python -m weilan.receipts.sensation_frame_reposition_18_0
python -m weilan.receipts.language_ingress_18_1
python -m weilan.receipts.wir_language_ingress_18_2
python -m weilan.receipts.language_carrier_builder_18_3
python -m weilan.receipts.language_carrier_kernel_run_18_4
python -m weilan.receipts.semantic_deposition_proposal_18_5
python -m weilan.receipts.runtime_scheduler_seed_18_6
python -m weilan.receipts.frame_safe_language_observation_to_kernel_18_close
python -m weilan.agent_gate

Implementation binding:

SensationFrame module: pending, expected weilan/percept_frame/sensation.py.
Language ingress module: pending, expected weilan/language_ingress/.
Semantic deposition module: pending, expected weilan/semantic_deposition/.
Runtime scheduler seed: pending, expected extension under weilan/runtime/.
WIR language ingress objects/operators: pending, expected extension under weilan/wir/.
Kernel language-carrier run receipt: pending.
Main gate field: pending.

Roadmap mutation note:
18.x replaces the older broad "Corpus / Vector / Scale Re-entry" target with a
narrower first close: language / LLM / corpus observations must first reach
kernel dynamics and produce deposition evidence. Frame repositioning clarifies
that libraries observe sensation rather than becoming sensation. Real tokenizer,
embedding, retrieval, vector, or corpus libraries should be connected only after
the mock observation-to-kernel chain is verified.

### 18.0 Frame Repositioning / SensationFrame

Status: verified.

Goal:
Define the primitive text-only SensationFrame contract and reposition the
existing 10.x PerceptFrame as a working-frame/read-boundary layer. In the current
stage, the only primitive sensation is current text/language sensation. Library
outputs are observation evidence, not sensation itself.

Allowed change:
- Define `SensationFrame` and `SensationQuantum` as planned contracts.
- Define current text as a payload-ref-only language sensation quantum.
- Define projection from SensationFrame language sensation to existing PerceptFrame
  language input slice.
- Document existing PerceptFrame 10.x as WorkingFrame / ReadBoundaryFrame.

Forbidden change:
- Do not treat tokenizer, embedding, retrieval, parser, or LLM output as primitive
  sensation.
- Do not create WIR language ingress yet.
- Do not create carriers yet.
- Do not run kernel yet.
- Do not create semantic deposition proposal.
- Do not rename or break existing 10.x PerceptFrame code or receipts.

Completion evidence:
sensation_frame_reposition_18_0_ready = True
sensation_frame_contract_defined = True
sensation_quantum_contract_defined = True
text_enters_as_language_sensation = True
language_sensation_payload_ref_only = True
language_sensation_treated_as_external_command = False
language_sensation_treated_as_semantic_truth = False
language_sensation_treated_as_memory = False
language_sensation_treated_as_runtime_instruction = False
language_sensation_treated_as_output_request = False
library_output_enters_sensation_frame = False
library_output_is_observation_evidence = True
existing_percept_frame_10x_repositioned_as_working_frame = True
existing_10x_read_boundary_compat_preserved = True
sensation_frame_projects_to_working_frame_language_slice = True

Verification command:
python -m weilan.receipts.sensation_frame_reposition_18_0

Implementation binding:
Module: `weilan/percept_frame/sensation.py`.
Projection helper: under `weilan/percept_frame/`.
Receipt: `weilan/receipts/sensation_frame_reposition_18_0.py`.
Agent gate field: `sensation_frame_reposition_18_0_ready = True`.

### 18.1 Language Observation Bundle

Status: verified.

Goal:
Define the common observation bundle used to receive output from tokenizer,
embedding, retrieval, logprob, parser, or LLM-library providers.

Initial implementation should use mock data. The first real provider should be a
tokenizer, not a free-form LLM summary.

Allowed change:

Create observation bundle structure for tokenizer/span/offset evidence.
Create observation bundle structure for embedding/vector evidence refs.
Create observation bundle structure for retrieval candidate refs.
Create observation bundle structure for parser/POS evidence refs.
Create observation bundle structure for logprob/uncertainty evidence.
Preserve payload-ref-only design to avoid large object pollution.

Forbidden change:

Do not create semantic binding.
Do not create semantic attractor.
Do not write memory.
Do not start runtime execution.
Do not create output intent or real output.

Completion evidence:

language_observation_bundle_ready = True
tokenizer_span_offset_evidence_ref_created = True
optional_embedding_vector_evidence_slot_defined = True
optional_retrieval_candidate_slot_defined = True
optional_parser_evidence_slot_defined = True
optional_logprob_uncertainty_slot_defined = True
payload_ref_only_design_preserved = True
semantic_binding_created = False
memory_write_performed = False

Verification command:

python -m weilan.receipts.language_ingress_18_1

Implementation binding:
Module: `weilan/language_ingress/bundle.py`.
Receipt: `weilan/receipts/language_ingress_18_1.py`.
Agent gate field: `language_observation_bundle_18_1_ready = True`.

### 18.2 WIR Language Ingress

Status: verified.

Goal:
Admit a LanguageObservationBundle into WIR as structure. WIR should record the
observation bundle, token/span evidence, offset lineage, provider evidence, and
ingress event.

Allowed change:

Create WIR objects for language observation, token/span evidence, offset
lineage, vector evidence refs, parser evidence refs, or retrieval candidate
refs.
Create WIR relations tying observations to source payload refs and evidence
refs.
Create WIR event for language observation ingress.
Create WIR guards proving this is observation admission, not semantic creation.

Forbidden change:

Do not create semantic binding.
Do not create semantic attractor.
Do not write memory.
Do not start runtime execution.
Do not create output intent or real output.

Completion evidence:

wir_language_ingress_ready = True
language_observation_wir_object_created = True
token_span_evidence_wir_object_created = True
offset_lineage_wir_relation_created = True
language_ingress_wir_event_created = True
language_ingress_guard_refs_present = True
wir_language_ingress_state_structurally_valid = True
semantic_binding_created = False
semantic_attractor_created = False
memory_write_performed = False
runtime_execution_started = False

Verification command:

python -m weilan.receipts.wir_language_ingress_18_2

Implementation binding:
Module: `weilan/language_ingress/wir_ingress.py`.
WIR extension: pending.
Receipt: `weilan/receipts/wir_language_ingress_18_2.py`.
Agent gate field: `wir_language_ingress_18_2_ready = True`.

### 18.3 Language-derived Carrier Builder

Status: verified.

Goal:
Convert verified WIR language ingress objects into kernel-compatible carriers.
These carriers are language-derived, not semantic carriers.

Allowed change:

Create carrier candidates from token spans, offsets, adjacency, containment,
co-occurrence, and optional bounded evidence refs.
Initialize q from conserved existence budget.
Map embedding/logprob/retrieval signals only to bounded support, field match,
pressure, or relation candidates.

Forbidden change:

Do not let LLM importance directly set semantic identity.
Do not let vector similarity directly merge carriers into semantic binding.
Do not create stable semantic attractor.
Do not write memory.

Completion evidence:

language_derived_carrier_builder_ready = True
source_wir_language_ingress_ready = True
language_derived_carrier_set_created = True
carrier_count_gt_zero = True
carrier_source_refs_present = True
carrier_q_normalized = True
carrier_q_conserved = True
embedding_used_only_as_bounded_evidence = True
llm_label_used_as_semantic_identity = False
semantic_binding_created = False
memory_write_performed = False

Verification command:

python -m weilan.receipts.language_carrier_builder_18_3

Implementation binding:
Module: `weilan/language_ingress/carrier_builder.py`.
Receipt: `weilan/receipts/language_carrier_builder_18_3.py`.
Agent gate field: `language_carrier_builder_18_3_ready = True`.

### 18.4 Kernel Run From Language Carriers

Status: verified.

Goal:
Run language-derived carriers through kernel dynamics and produce trace/regroup
evidence.

Allowed change:

Feed language-derived carriers into the kernel loop.
Run competition, holder/oligarch readout, pressure, collapse, trace, regroup,
and next competition opening where applicable.
Project the resulting kernel observation into WIR.

Forbidden change:

Do not bypass kernel dynamics.
Do not create semantic binding before kernel trace exists.
Do not treat embedding or retrieval as collapse authority.
Do not write memory.

Completion evidence:

language_carrier_kernel_run_ready = True
source_language_derived_carrier_builder_ready = True
language_carriers_enter_kernel = True
kernel_competition_created = True
kernel_trace_from_language_carriers_created = True
kernel_regroup_or_next_competition_evidence_created = True
kernel_q_conserved = True
kernel_observation_projected_to_wir = True
semantic_binding_created_before_kernel_trace = False
memory_write_performed = False

Verification command:

python -m weilan.receipts.language_carrier_kernel_run_18_4

Implementation binding:
Module: `weilan/language_ingress/kernel_run.py`.
Kernel receipt: pending.
WIR projection extension: pending if needed.
Receipt: `weilan/receipts/language_carrier_kernel_run_18_4.py`.
Agent gate field: `language_carrier_kernel_run_18_4_ready = True`.

### 18.5 Semantic Deposition Proposal

Status: verified.

Goal:
Create the first semantic deposition proposal from kernel evidence. This is not
yet stable semantic memory and not yet a semantic attractor.

Allowed change:

Build a proposal that cites source observation, WIR ingress, carrier set,
kernel competition, collapse/trace/regroup, q conservation, and lineage refs.
Pass proposal through WIR verification.
Hand proposal to memory as a candidate.

Forbidden change:

Do not create proposal without kernel trace.
Do not create stable semantic attractor from a single trace.
Do not allow LLM label, embedding cluster, retrieval result, or parser output
to create binding directly.
Do not overwrite stable semantic memory.

Completion evidence:

semantic_deposition_proposal_ready = True
source_language_carrier_kernel_run_ready = True
proposal_source_observation_ref_present = True
proposal_source_wir_ingress_ref_present = True
proposal_source_carrier_set_ref_present = True
proposal_kernel_trace_ref_present = True
proposal_kernel_regroup_ref_present = True
proposal_q_conservation_ref_present = True
semantic_deposition_requires_kernel_trace = True
semantic_binding_without_kernel_trace_blocked = True
single_trace_creates_stable_attractor = False
memory_receives_only_wir_verified_deposition_candidate = True

Verification command:

python -m weilan.receipts.semantic_deposition_proposal_18_5

Implementation binding:
Module: `weilan/semantic_deposition/proposal.py`.
Memory candidate path: pending.
Receipt: `weilan/receipts/semantic_deposition_proposal_18_5.py`.
Agent gate field: `semantic_deposition_proposal_18_5_ready = True`.

### 18.6 Runtime Scheduler Seed

Status: verified.

Goal:
Let runtime begin acting as the scheduler seed for verified WIR operators without
opening direct execution authority.

Allowed change:

Create a runtime schedule proposal for the language-observation-to-kernel path.
Reference verified WIR operators, guards, input refs.

Completion evidence:

runtime_scheduler_seed_ready = True
source_semantic_deposition_proposal_ready = True
runtime_schedule_proposal_created = True
schedule_references_verified_wir_operators = True
schedule_references_guards = True
schedule_references_input_refs = True
runtime_direct_execution_not_opened = True

Verification command:

python -m weilan.receipts.runtime_scheduler_seed_18_6

Implementation binding:
Module: `weilan/runtime/scheduler_seed.py`.
Receipt: `weilan/receipts/runtime_scheduler_seed_18_6.py`.
Agent gate field: `runtime_scheduler_seed_18_6_ready = True`.

### 18.close Mock Frame-Safe Language Observation to Kernel Close

Status: verified.

Goal:
Prove the mock end-to-end chain:
current text sensation -> SensationFrame -> LanguageObservationBundle -> WIR ingress -> language-derived carriers -> kernel run -> semantic deposition proposal -> runtime scheduler seed.

Entry evidence:

18.0 Frame Repositioning / SensationFrame ready.
18.1 Language Observation Bundle ready.
18.2 WIR Language Ingress ready.
18.3 Language-derived Carrier Builder ready.
18.4 Kernel Run From Language Carriers ready.
18.5 Semantic Deposition Proposal ready.
18.6 Runtime Scheduler Seed ready.

Allowed change:

Connect all 18.x substages into one end-to-end mock chain.
Use mock data for all observation providers.
Run full chain from current text sensation to runtime scheduler seed.
Generate comprehensive receipt proving each stage completed.
Pass agent gate verification.

Forbidden change:

Do not connect real libraries yet.
Do not skip any substage in the chain.
Do not allow any provider to create semantic identity, runtime decision, output intent, or memory write directly.

Completion evidence:

frame_safe_language_observation_to_kernel_18_close_ready = True
all_18x_substages_completed = True
mock_chain_end_to_end_verified = True
sensation_frame_contract_defined = True
text_enters_as_language_sensation = True
language_observation_bundle_ready = True
wir_language_ingress_ready = True
language_derived_carrier_builder_ready = True
language_carriers_enter_kernel = True
kernel_trace_from_language_carriers_created = True
semantic_deposition_proposal_ready = True
runtime_scheduler_seed_ready = True
source_lineage_continuous = True
wir_operator_guard_input_refs_continuous = True
llm_label_creates_semantic_binding = False
embedding_score_creates_semantic_identity = False
retrieval_result_creates_runtime_decision = False
memory_receives_only_wir_verified_deposition_candidate = True
runtime_dispatch_started = False
runtime_execution_started = False
memory_write_performed = False
output_created = False
feedback_controller_started = False
corpus_loaded = False
vector_connected = False
self_modification_performed = False

Verification command:

python -m weilan.receipts.frame_safe_language_observation_to_kernel_18_close
python -m weilan.agent_gate

Implementation binding:
Receipt: `weilan/receipts/frame_safe_language_observation_to_kernel_18_close.py`.
Agent gate field: `frame_safe_language_observation_to_kernel_18_close_ready = True`.

### 18.lib Real Library Observation Adapters

Status: deferred/reference (not immediate next step).

Goal:
After 18.close, connect real libraries only as observation providers.

Note:
18.lib remains useful for real library observation adapters, but it is not the
immediate next step. Real tokenizer / embedding / retrieval providers should be
connected only after semantic deposition memory has a stronger internal path,
or when explicitly chosen later.

Planned order:
18.lib.0 tokenizer adapter
18.lib.1 small embedding adapter
18.lib.2 small controlled corpus retrieval adapter
18.lib.close real library observation close

Entry evidence:

18.close verified frame-safe language observation to kernel close.
All mock chain receipts passed.
Agent gate passed.

Allowed change:

Connect tokenizer as first real observation provider.
Connect small embedding model as second observation provider.
Connect small controlled corpus retrieval as third observation provider.
Each adapter must produce observation evidence only, not semantic bindings.
Each adapter must pass through WIR admission.
Each adapter's output must become language-derived carriers and run through kernel.

Forbidden change:

Do not connect parser/reranker/full LLM/vector DB as first provider.
Do not let any provider create semantic identity, runtime decision, output intent, or memory write.
Do not bypass WIR admission.
Do not skip kernel dynamics.
Do not create semantic deposition proposal without kernel trace.

Completion evidence:

tokenizer_adapter_connected = True
embedding_adapter_connected = True
retrieval_adapter_connected = True
all_adapters_produce_observation_evidence_only = True
all_adapters_pass_wir_admission = True
all_adapters_run_through_kernel = True
no_provider_creates_semantic_identity = True
no_provider_creates_runtime_decision = True
no_provider_creates_memory_write = True

Verification command:

python -m weilan.receipts.real_library_observation_18_lib_close
python -m weilan.agent_gate

Implementation binding:

Tokenizer adapter: pending, expected weilan/language_ingress/adapters/tokenizer_adapter.py.
Embedding adapter: pending, expected weilan/language_ingress/adapters/embedding_adapter.py.
Retrieval adapter: pending, expected weilan/language_ingress/adapters/retrieval_adapter.py.
Receipt: pending, expected weilan/receipts/real_library_observation_18_lib_close.py.

## 19.x Semantic Deposition Memory / Semantic Pressure Chain

Status: verified.

Goal:
Verify whether WIR-verified semantic deposition proposals can become memory-side semantic candidates, be stored/indexed, strengthened by repeated trace evidence, recalled, converted into weak semantic pressure, read by runtime, and converted into a runtime influence candidate.

Entry evidence:

* 18.5 semantic deposition proposal ready.
* 18.close frame-safe language observation to kernel chain verified.
* Runtime execution, output, stable semantic memory, semantic binding, semantic attractor, corpus/vector, and self-modification closed.

Allowed change:

* Create semantic deposition memory admission.
* Create semantic memory candidate records.
* Create append-only candidate store/index.
* Create repeated trace strengthening overlay.
* Create recall probe by evidence signature.
* Convert recalled candidate to capped semantic pressure candidate.
* Let runtime read the pressure.
* Convert read pressure to runtime influence candidate.

Forbidden change:

* Do not create stable semantic memory.
* Do not create semantic binding.
* Do not create semantic attractor.
* Do not return runtime pressure as a decision.
* Do not influence or finalize runtime decision.
* Do not start runtime execution.
* Do not create output.
* Do not load corpus, connect vector, or perform self-modification.
* Do not use agent_gate_latest as the 19.x close verifier.

Completion evidence:
semantic_pressure_chain_audit_close_19_ready = True
chain_all_stages_ready = True
chain_source_continuity_verified = True
pressure_value_continuity_verified = True
pressure_cap_continuity_verified = True
runtime_read_boundary_verified = True
runtime_influence_candidate_boundary_verified = True
runtime_decision_influenced = False
runtime_decision_finalized = False
runtime_execution_started = False
output_created = False
stable_semantic_memory_write_performed = False
decision_merge_started = False
corpus_loaded = False
vector_connected = False
self_modification_performed = False

Verification command:
python -m weilan.receipts.semantic_pressure_chain_audit_close_19

Implementation binding:

* Semantic deposition: weilan/semantic_deposition/
* Memory modules:

  * weilan/memory/semantic_candidate.py
  * weilan/memory/semantic_candidate_store.py
  * weilan/memory/semantic_candidate_strengthening.py
  * weilan/memory/semantic_candidate_recall.py
  * weilan/memory/semantic_pressure_candidate.py
* Runtime modules:

  * weilan/runtime/semantic_pressure_read.py
  * weilan/runtime/semantic_pressure_influence.py
* Receipts:

  * weilan/receipts/semantic_deposition_memory_admission_19_0.py
  * weilan/receipts/semantic_memory_candidate_record_19_1.py
  * weilan/receipts/semantic_candidate_store_index_19_2.py
  * weilan/receipts/semantic_candidate_strengthening_19_3.py
  * weilan/receipts/semantic_candidate_recall_probe_19_4.py
  * weilan/receipts/semantic_pressure_candidate_19_5.py
  * weilan/receipts/semantic_pressure_runtime_read_19_6.py
  * weilan/receipts/semantic_pressure_runtime_influence_19_7.py
  * weilan/receipts/semantic_pressure_chain_audit_close_19.py

Roadmap mutation note:
19.x is closed by audit-close receipt, not by agent_gate_latest. Do not add a separate 19.close receipt. Next work should not enter decision merge until 20.x boundary is explicitly planned.

## 20.x Semantic Pressure Decision Merge Boundary

Status: verified.

Goal:
Let semantic pressure legally enter the decision-candidate layer through boundary, baseline, bounded adjustment, and diff/cap/anti-monopoly audit.

Entry evidence:
19.x Semantic Pressure Chain close ready.

Allowed change:
pressure may be consumed into a bounded pressure-adjusted candidate.

Forbidden change:
no decision merge candidate, no decision merge start, no runtime decision finalization, no execution, no output, no stable semantic memory write, no semantic binding/attractor, no corpus/vector, no self-modification.

Completion evidence:
semantic_pressure_decision_merge_close_20_ready = True

Verification command:
python -m weilan.receipts.semantic_pressure_decision_merge_close_20

Implementation binding:
runtime files and receipt files listed in RESOURCE_MAP.

Roadmap mutation note:
20.x is closed at audited candidate layer only. It does not create final decision authority.

## 20.4a Occurrence-Type Identity Chain / Type Split Boundary

Status: verified.

Goal:
Build the first real token-level occurrence carrier and provisional type carrier
layer. Replace the current 4-slot structural carrier set with carriers that
represent individual word occurrences and accumulate trajectory signatures for
type identity resolution. Implement symbolic split_candidate detection based on
weighted Jaccard overlap of WIR context features. Do not use embedding — this
stage uses WIR structural evidence only.

Entry evidence:
- semantic_pressure_decision_merge_close_20_ready = True
- 18.3 language carrier builder verified.
- 18.4 kernel run from language carriers verified.

Allowed change:

- Create LanguageOccurrenceCarrier with surface_form, sentence_context_refs,
  provisional_type_ref, raw_trajectory_signature.
- Create ProvisionalTypeCarrier with surface_form, accumulated
  trajectory_signatures, split_candidate flag, split_closed flag,
  child_type_refs.
- Create instance_of WIR relation: occurrence -> provisional_type.
- Implement symbolic field_match using weighted Jaccard over context_carrier_keys,
  offset_pattern, adjacency_pattern, source_span_refs.
- Implement split_candidate detection: signature_count >= 4, 2+2 grouping,
  inner_match >= 0.45, cross_match <= 0.20, split_delta >= 0.25.
- Implement forward cutoff: split_closed = True blocks new instance_of assignments
  to parent; new occurrences must compete for child type assignment.
- Create child type seed carriers after split_candidate triggered.
- Mark all bimodal thresholds as CALIBRATION_PARAM.

Forbidden change:

- Do not use embedding or external similarity.
- Do not perform retrospective re-labeling of old occurrences.
- Do not create semantic role competition (that is 20.4d).
- Do not create stable semantic memory.
- Do not run multi-step kernel (that is 20.4b).

Design notes:

- TrajectorySignature structure must be defined with four layers:
  raw_context_features (written here), raw_dynamic_refs (written in 20.4c),
  role_outcome_refs (written in 20.4d), derived_extensions (append-only, 20.4d+).
  Later stages append to derived layers; raw layers are immutable.
- Bimodal detection covers only occurrences with explicit context anchors.
  "苹果水果" vs "苹果公司" is detectable; "苹果很好吃" vs "苹果发布"
  requires embedding (20.5). This is the declared stage boundary.

Test corpus:
  苹果水果很好吃 / 红苹果水果很甜 / 苹果公司发布新手机 / 苹果公司股价上涨
  These four sentences provide explicit context anchors for symbolic split detection.

Completion evidence:

```text
occurrence_type_identity_chain_20_4a_ready = True
source_semantic_pressure_decision_merge_close_20_ready = True
language_occurrence_carrier_created = True
provisional_type_carrier_created = True
instance_of_wir_relation_created = True
raw_trajectory_signature_recorded = True
symbolic_field_match_implemented = True
split_candidate_detection_implemented = True
split_candidate_triggered_on_test_corpus = True
split_closed_forward_cutoff_implemented = True
child_type_seed_created_after_split = True
bimodal_thresholds_marked_calibration_param = True
embedding_not_used = True
retrospective_relabeling_not_performed = True
stable_semantic_memory_not_created = True
```

Verification command:

```bash
python -m weilan.receipts.occurrence_type_identity_chain_20_4a
python -m weilan.agent_gate
```

Implementation binding:

- Module: weilan/language_ingress/occurrence_carrier.py
- Module: weilan/language_ingress/type_carrier.py
- Module: weilan/language_ingress/symbolic_field_match.py
- Receipt: weilan/receipts/occurrence_type_identity_chain_20_4a.py
- Main gate field: occurrence_type_identity_chain_20_4a_ready

Roadmap mutation note:
20.4a does not require embedding and does not create semantic roles. It only
establishes the occurrence/type identity chain with symbolic trajectory
accumulation. 20.4b must run multi-step kernel before trajectory bundles have
meaningful dynamic content.

## 20.4b Multi-step Language Carrier Kernel Run

Status: verified.

Goal:
Run occurrence carriers through the kernel for at least 3 steps per sentence,
recording holder_history, pressure snapshots, and transition events. This
produces trajectory data that 20.4c can project into WIR structure. Without
multi-step kernel runs, trajectory_signatures remain purely symbolic and cannot
carry dynamic evidence.

Entry evidence:
- occurrence_type_identity_chain_20_4a_ready = True

Allowed change:

- Run occurrence carriers through kernel for trajectory_step_count >= 3 per
  sentence input.
- Record holder_history: sequence of (step, holder_key, holder_q,
  persistence_steps) for each step.
- Record pressure_snapshots: PressureState at each step for active carriers.
- Record transition_events: KernelTransitionEvent sequence.
- Allow collapse/regroup if triggered by kernel dynamics; record collapse_events
  and regroup_events; collapse is NOT required for trajectory.
- Write trajectory bundle refs into LanguageOccurrenceCarrier.
- Verify q_conservation across all steps.
- Show that two semantically different sentences (e.g., "红苹果" vs "苹果很红")
  produce different holder_history sequences — this is the discrimination receipt.

Forbidden change:

- Do not require collapse as a precondition for trajectory.
- Do not create WIR trajectory projection (that is 20.4c).
- Do not create semantic role competition (that is 20.4d).
- Do not write stable semantic memory.

Completion evidence:

```text
multi_step_language_carrier_kernel_run_20_4b_ready = True
source_occurrence_type_identity_chain_20_4a_ready = True
trajectory_step_count_gte_3 = True
holder_history_recorded = True
pressure_snapshots_recorded = True
transition_events_recorded = True
q_conservation_verified_across_steps = True
discrimination_receipt_created = True
discrimination_sentence_pair_holder_history_differs = True
stable_semantic_memory_not_created = True
stable_support_trajectory_verified = True
holder_switch_trajectory_verified = True
support_pressure_q_history_nontrivial = True
```

Verification command:

```bash
python -m weilan.receipts.multi_step_language_carrier_kernel_run_20_4b
python -m weilan.agent_gate
```

Implementation binding:

- Module: weilan/language_ingress/multi_step_kernel_run.py
- Receipt: weilan/receipts/multi_step_language_carrier_kernel_run_20_4b.py
- Main gate field: multi_step_language_carrier_kernel_run_20_4b_ready

Roadmap mutation note:
20.4b produces raw dynamic data but does not project it into WIR structure.
20.4c performs that projection. Without 20.4b, the trajectory_signatures in
20.4a are purely symbolic; 20.4b is the first stage where dynamics distinguish
between semantically different sentences.

## 20.4c WIR Trajectory Projection / DynamicEdgeEvidence

Status: verified.

Goal:
Project multi-step kernel trajectory data into WIR structure. Create
TrajectoryBundle, HolderEvent, PressureStateSnapshot, SupportEvidence, and
DynamicEdgeEvidence as WIR-verifiable objects. DynamicEdge is derived at the
WIR projection layer from holder + pressure_state + structural_supports; it is
NOT a kernel-internal structure. Write raw_dynamic_refs into TrajectorySignature.

Entry evidence:
- multi_step_language_carrier_kernel_run_20_4b_ready = True

Allowed change:

- Create TrajectoryBundle WIR object with holder_history_refs,
  pressure_history_refs, collapse_event_refs, trace_state_refs,
  regroup_event_refs, source_lineage_ref.
- Create HolderEvent WIR objects: step_index, holder_key, holder_q,
  persistence_steps, transition_type.
- Create PressureStateSnapshot WIR objects: step_index, carrier_key,
  pressure_score, fatigue_score, accumulated_steps.
- Create SupportEvidence WIR objects: step_index, source_key, target_key,
  support_type, support_score.
- Create DynamicEdgeEvidence WIR objects: source_carrier_key,
  target_carrier_key, edge_type (support_on / pressure_on / trace_on /
  holder_succession), edge_score, step_range, source_trajectory_bundle_ref.
  DynamicEdge edge_type values: support_on, pressure_on, trace_on,
  holder_succession.
- Write raw_dynamic_refs into TrajectorySignature (immutable after this stage).
- Verify DynamicEdgeEvidence is derived from projection, not kernel-internal.

Forbidden change:

- Do not modify kernel internals to store DynamicEdge.
- Do not add source_key / target_key to PressureState in kernel.
- Do not create semantic role competition (that is 20.4d).
- Do not write stable semantic memory.

Completion evidence:

```text
wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready = True
source_multi_step_language_carrier_kernel_run_20_4b_ready = True
trajectory_bundle_wir_object_created = True
holder_event_wir_objects_created = True
pressure_state_snapshot_wir_objects_created = True
support_evidence_wir_objects_created = True
dynamic_edge_evidence_wir_objects_created = True
dynamic_edge_derived_at_projection_layer = True
kernel_internals_not_modified = True
raw_dynamic_refs_written_to_trajectory_signature = True
trajectory_signature_raw_layers_immutable = True
stable_semantic_memory_not_created = True
```

Verification command:

```bash
python -m weilan.receipts.wir_trajectory_projection_dynamic_edge_evidence_20_4c
python -m weilan.agent_gate
```

Implementation binding:

- Module: weilan/wir/trajectory_projection.py
- Module: weilan/wir/dynamic_edge_evidence.py
- Receipt: weilan/receipts/wir_trajectory_projection_dynamic_edge_evidence_20_4c.py
- Main gate field: wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready

Roadmap mutation note:
20.4c completes the WIR-verifiable trajectory structure. After this stage,
ProvisionalTypeCarrier trajectory_signatures contain both raw_context_features
and raw_dynamic_refs. 20.4d can then derive semantic role candidates from this
richer trajectory evidence.

## 20.4d Semantic Role Candidate Competition / Deposition Gate

Status: verified.

Goal:
Build semantic role candidate competition: role candidates (modifies,
asserts_property_of, agent_of, patient_of, type_of, unknown_or_defer) are
initialized from dynamic + source + trajectory evidence, then compete via kernel
dynamics. The winner enters the deposition proposal. Implement the three-layer
deposition gate. Create RecallSignatureV1.

Entry evidence:
- wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready = True

Allowed change:

- Create role candidate carriers: each semantic role relation candidate (e.g.,
  modifies(红, 苹果)) is a carrier with initial q derived from evidence.
- Initial q formula:
    initial_q = normalized(
        dynamic_score * 0.45
        + source_order_score * 0.25
        + trajectory_score * 0.20
        + recurrence_score * 0.10
    )
  In 20.4d, trajectory_score and recurrence_score may be 0.0; this produces
  coarse competition only. Mark this as COARSE_COMPETITION_NOTE.
- Always include unknown_or_defer_relation candidate. candidate_count >= 2 is
  enforced; single-candidate sets are blocked.
- winner_margin = top1.q - top2.q (not vs field average).
  winner_margin_avg = top1.q - mean.q is recorded as diagnostic only.
- Implement proposal gate (layer A):
    source_lineage_continuous = True
    wir_ingress_ref_present = True
    carrier_set_ref_present = True
    trajectory_step_count >= 3
    q_conservation_verified = True
    dynamic_evidence_present = True
    semantic_role_candidate_competition_completed = True
    winner_margin_top2 >= 0.10
    candidate_count >= 2
    external_authority_direct_binding = False
- Implement memory candidate admission gate (layer B):
    proposal_gate_passed = True
    source_trace_ref_present = True
    dynamic_edge_evidence_ref_present = True
    semantic_edge_candidate_ref_present = True
    conflict_record_created_or_checked = True
    recall_signature_created = True
    stable_binding_created = False
- Create RecallSignatureV1:
    signature_version: "20.4d.v1"
    surface_form: str
    active_type_ref: str  (provisional or post-split child type)
    winner_role_candidate_key: str
    dynamic_edge_type: str  (support_on / pressure_on / trace_on / holder_succession)
    context_feature_hash: str  (sorted context_carrier_keys hashed; no embedding)
    trajectory_snapshot_ref: str
    source_lineage_ref: str  (audit only, not used for matching)
- Write role_outcome_refs into TrajectorySignature.derived_extensions (NOT into
  raw layers). This allows type carrier split detection to optionally use role
  outcomes without corrupting raw trajectory evidence.
- Validate on test cases: "红苹果" should produce winner modifies(红, 苹果);
  "苹果很红" should produce winner asserts_property_of(红, 苹果);
  "狗咬人" / "人咬狗" should produce reversed agent_of / patient_of roles.

Forbidden change:

- Do not let rules directly decide semantic edges; rules generate candidates and
  initial evidence only; competition decides winner.
- Do not modify raw_context_features or raw_dynamic_refs in TrajectorySignature.
- Do not create stable semantic binding (layer C, requires recurrence).
- Do not write stable semantic memory.
- Do not implement recurrence threshold (deferred to stable gate).

Completion evidence:

```text
semantic_role_candidate_competition_deposition_gate_20_4d_ready = True
source_wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready = True
role_candidate_carriers_created = True
unknown_or_defer_candidate_always_present = True
candidate_count_gte_2_enforced = True
winner_margin_top2_used_as_gate = True
winner_margin_avg_recorded_as_diagnostic = True
proposal_gate_layer_a_implemented = True
memory_candidate_gate_layer_b_implemented = True
recall_signature_v1_created = True
dynamic_edge_type_in_recall_signature = True
context_feature_hash_in_recall_signature = True
role_outcome_written_to_derived_extensions = True
raw_trajectory_layers_not_modified = True
red_apple_modifies_winner = True
apple_is_red_asserts_property_winner = True
dog_bite_human_agent_patient_correct = True
human_bite_dog_agent_patient_reversed = True
stable_semantic_memory_not_created = True
coarse_competition_note_documented = True
role_slot_competition_verified = True
correct_winner_verified = True
wrong_role_candidate_exists_and_loses = True
unknown_or_defer_exists_and_loses = True
```

Verification command:

```bash
python -m weilan.receipts.semantic_role_candidate_competition_deposition_gate_20_4d
python -m weilan.agent_gate
```

Implementation binding:

- Module: weilan/semantic_deposition/role_candidate.py
- Module: weilan/semantic_deposition/role_competition.py
- Module: weilan/semantic_deposition/deposition_gate.py
- Module: weilan/semantic_deposition/recall_signature.py
- Receipt: weilan/receipts/semantic_role_candidate_competition_deposition_gate_20_4d.py
- Main gate field: semantic_role_candidate_competition_deposition_gate_20_4d_ready

Roadmap mutation note:
20.4d completes the pre-20.5 foundation. After this stage, WeiLan has real
occurrence carriers, multi-step trajectory bundles, WIR-verifiable dynamic
edges, and kernel-dynamics-driven semantic role competition. 20.5 embedding
adapter will connect to real occurrence/type carriers, not structural slots.

## 20.5 Mature LLM Library Adapter Boundary

Status: verified.

Goal:
接入成熟 LLM 库 adapter boundary，让外部语义库只提供 embedding / similarity / top-k signal。

Entry evidence:
semantic_role_candidate_competition_deposition_gate_20_4d_ready = True
20.4a-20.4d pre-foundation verified: real occurrence carriers, trajectory bundles,
WIR dynamic edges, and role candidate competition all present before embedding
adapter connects.

Allowed change:
Create semantic embedding adapter, similarity adapter, and top-k recall adapter.
Use sentence-transformers library with model: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2.
Provide embedding vectors, cosine similarity scores, and top-k candidate lists as bounded signals.

Forbidden change:
Do not let external library create semantic binding or semantic attractor.
Do not let external library write stable semantic memory.
Do not let external library finalize runtime decision or start execution.
Do not let external library create output or connect corpus/vector directly.
External library must remain adapter-only; WeiLan kernel retains semantic candidate, pressure, deposition, source trace, competition, and decision boundary authority.

Completion evidence:
mature_llm_library_adapter_boundary_20_5_ready = True
embedding_adapter_created = True
similarity_adapter_created = True
topk_recall_adapter_created = True
external_library_remains_adapter_only = True
semantic_binding_created_by_external_library = False
memory_write_by_external_library = False
real_provider_loaded = False
```

Verified scope: adapter boundary with fake provider only. Real sentence-transformers provider deferred. No model file downloaded. External library remains adapter-only.

Verification command:
python -m weilan.receipts.mature_llm_library_adapter_boundary_20_5

Implementation binding:
Runtime adapters: weilan/runtime/semantic_embedding_adapter.py, semantic_similarity_adapter.py, semantic_topk_recall_adapter.py
Receipt: weilan/receipts/mature_llm_library_adapter_boundary_20_5.py

Roadmap mutation note:
20.5 opens external semantic library access only as adapter boundary. It does not grant semantic authority to external libraries. WeiLan kernel remains the sole semantic deposition authority.

## 20.6 Small Semantic Corpus Validation

Status: verified.

Goal:
用 30 到 100 条小文本做语义验证，包含意思相近但字面不同的句子组，也包含无关干扰句。目标是验证微澜能否把相似信号转成自己的 semantic candidate / pressure。

The test corpus must cover:
- 属性修饰对比: 红苹果 / 苹果很红 (modifies vs asserts_property_of)
- agent/patient 对比: 狗咬人 / 人咬狗 (reversed roles)
- 多义词分裂: 苹果水果很好吃 / 苹果公司发布新手机 (type split)
- 因果方向样本 (cause_of directionality)
- 无关干扰句

Entry evidence:
mature_llm_library_adapter_boundary_20_5_ready = True

Allowed change:
Create small controlled corpus (30-100 short texts) with similar-meaning groups and unrelated distractors.
Use 20.5 adapters to generate embedding/similarity/top-k signals.
Verify WeiLan can convert these signals into internal semantic candidates and pressure under kernel dynamics.
Test overmerge control: similar sentences should not automatically become same semantic identity without kernel trace evidence.
Verify that embedding signals feed into field_match for occurrence-to-type assignment.

Forbidden change:
Do not use large-scale corpus yet.
Do not let external similarity directly create semantic binding.
Do not skip kernel competition/collapse/regroup steps.
Do not create stable semantic memory from single observation.

Completion evidence:
small_semantic_corpus_validation_20_6_ready = True
corpus_size_between_30_and_100 = True
similar_meaning_groups_present = True
unrelated_distractors_present = True
attribute_role_contrast_tested = True
agent_patient_reversal_tested = True
polysemy_split_tested = True
causal_direction_tested = True
embedding_signals_converted_to_candidates = True
similarity_signals_converted_to_pressure = True
kernel_trace_required_for_binding = True
overmerge_controlled = True
external_similarity_creates_binding = False
corpus_size = 42
passive_direction_perturbation_tested = True
negation_perturbation_tested = True
type_split_perturbation_tested = True
```
Verification command:
python -m weilan.receipts.small_semantic_corpus_validation_20_6

Implementation binding:
Corpus: controlled_small_semantic_corpus_20_6/
Receipt: weilan/receipts/small_semantic_corpus_validation_20_6.py

Roadmap mutation note:
20.6 validates that WeiLan can handle external semantic signals correctly at small scale before attempting larger integration. It proves overmerge control and kernel-trace requirement.

## 20.7 Semantic Deposition Audit

Status: verified.

Goal:
审计 semantic deposition 是否属于微澜自身。检查 source trace、overmerge、外部 embedding 是否只作为信号、semantic pressure 是否由微澜规则产生。

Entry evidence:
20.6 Small Semantic Corpus Validation ready.

Allowed change:
Audit all semantic deposition proposals to verify they originate from WeiLan kernel trace, not external library output.
Check source trace continuity from original text through WIR ingress, carrier, kernel run, to deposition proposal.
Verify external embeddings are used only as bounded signals, not as semantic authority.
Confirm semantic pressure is generated by WeiLan rules (competition, collapse, regroup), not by external similarity scores.
Audit overmerge prevention: ensure similar-but-not-same texts do not merge without sufficient kernel evidence.
Audit that semantic deposition proposals originate from trajectory-derived role structure (20.4d), not from direct rule assignment.
Verify RecallSignatureV1 source_lineage_ref traces back to original occurrence carrier.

Forbidden change:
Do not allow semantic deposition without kernel trace evidence.
Do not allow external library to bypass WeiLan kernel dynamics.
Do not create stable semantic memory during audit.
Do not start decision merge during audit.

Completion evidence:
semantic_deposition_audit_20_7_ready = True
all_depositions_have_kernel_trace = True
source_trace_continuity_verified = True
external_embeddings_used_as_signals_only = True
semantic_pressure_generated_by_weilan_rules = True
overmerge_prevention_verified = True
deposition_origin_is_trajectory_derived_role_structure = True
recall_signature_lineage_traces_to_occurrence_carrier = True
external_library_bypasses_kernel = False
stable_semantic_memory_created = False
decision_merge_started = False
missing_dynamic_edge_evidence_fails = True
missing_competition_outcome_fails = True
insufficient_winner_margin_fails = True
missing_wrong_role_candidate_fails = True
external_similarity_direct_binding_fails = True

Verification command:
python -m weilan.receipts.semantic_deposition_audit_20_7

Implementation binding:
Receipt: weilan/receipts/semantic_deposition_audit_20_7.py

Roadmap mutation note:
20.7 is the final validation gate before 21.x. It ensures WeiLan retains full semantic sovereignty even when using mature external libraries. Only after 20.7 passes should 21.x Decision Merge Candidate begin.

## 20.4-20.7 Semantic Trajectory Adapter Validation Close-Hardening

Status: verified.

Goal:
Aggregate verification of the full 20.4a through 20.7 semantic trajectory adapter validation close.

Completion evidence:
semantic_trajectory_adapter_validation_close_20_4_20_7_ready = True
embedding_used = False
real_provider_loaded = False
stable_memory_created = False
stable_semantic_memory_created = False
semantic_attractor_created = False
runtime_execution_started = False
output_created = False
decision_merge_started = False

Verification command:
python -m weilan.receipts.semantic_trajectory_adapter_validation_close_20_4_20_7

Implementation binding:
Receipt: weilan/receipts/semantic_trajectory_adapter_validation_close_20_4_20_7.py

## 21.x Decision Merge Candidate

Status: planned.

Goal:
Create the first decision merge candidate from verified 20.close evidence.

Entry evidence:
semantic_pressure_decision_merge_close_20_ready = True
20.4-20.7 semantic trajectory adapter validation close completed:
- occurrence_type_identity_chain_20_4a_ready = True
- multi_step_language_carrier_kernel_run_20_4b_ready = True
- wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready = True
- semantic_role_candidate_competition_deposition_gate_20_4d_ready = True
- mature_llm_library_adapter_boundary_20_5_ready = True
- small_semantic_corpus_validation_20_6_ready = True
- semantic_deposition_audit_20_7_ready = True
- semantic_trajectory_adapter_validation_close_20_4_20_7_ready = True
20.3 merge diff / cap / anti-monopoly audit ready

Allowed change:
Create decision_merge_candidate_created = True only under 20.close evidence.

Forbidden change:
Do not finalize runtime decision.
Do not start runtime execution.
Do not create output.
Do not write stable semantic memory.
Do not create semantic binding or semantic attractor.
Do not connect corpus/vector.
Do not perform self-modification.

Completion evidence:
decision_merge_candidate_ready = True
decision_merge_started = False
runtime_decision_finalized = False
runtime_execution_started = False
output_created = False

Verification command:
TBD for 21.x receipt.

Implementation binding:
TBD.

## Superseded Decisions

### 8.close Receipt

Status: superseded.

Reason:
The proposed 8.close receipt would only duplicate the 8.0 receipt and
`weilan.agent_gate` field while 8.x contains a single verified implementation
slice.

Replacement:
Use `python -m weilan.receipts.runtime_bias_next_decision_influence_8_0` and
`python -m weilan.agent_gate` as the 8.x close evidence.
