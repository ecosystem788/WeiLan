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
```

## Anti-Pattern

Do not recursively rebuild all prior receipt stages inside a close receipt. Use one current machine sample chain and read object state directly.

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

## Current Output / Feedback / Intent 11.x-13.x

- `output_readout_shadow_11_close.py` proves the first frame-sourced output
  shadow readout while keeping output intent and real output closed.
- `feedback_shadow_12_close.py` proves feedback shadow can create a guarded
  next-round readiness perturbation candidate without changing the current
  runtime candidate or overriding competition.
- `runtime_decision_output_intent_gate_13_close.py` proves a WIR-authorized
  output intent can be created under gate while real output, runtime execution,
  memory writes, feedback control, corpus, vector, and frontend remain closed.

Each receipt is covered by `weilan.agent_gate` through its matching 11.x, 12.x,
or 13.x ready field.

## Known Risks

Many old receipts are compatibility artifacts. They may be slow or declarative. Update them only when they block agent verification or misrepresent current hard gates.
