# WEILAN_STATE

Current as of 2026-06-05.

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
memory_5_close_machine_chain_ready = True
gate_passed = True
```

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
- 17.0 and 17.1 have verified the WIR coverage source entry and
  feedback-to-next-frame boundary by receipt, but the 17.x close field is not in
  `weilan.agent_gate` yet.

## Next Mainline

The forward plan lives in `WEILAN_ROADMAP.md`.

Current next stage:

```text
17.2 Semantic Attractor / Export WIR Boundary
```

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
The 17.x close field will be promoted to `weilan.agent_gate` only at 17.close.
The hard boundary for 17.x is: WIR may define broader ingress and return
boundaries for feedback-to-next-frame, semantic attractor/export, corpus
ingress, and vector evidence. It must not load real corpus, connect vector
stores, start feedback control, start runtime execution, create output directly,
or perform self-modification.

Planning note:

```text
13.x is now verified as the Runtime Decision / Output Intent Gate.
14.x is now verified as the Real Output Gate.
15.x is now verified as the Closed Loop Effect Proof.
16.x is now verified as the WIR Incremental Operator Runtime Base.
17.0 is now verified as the WIR Coverage Source Entry.
17.1 is now verified as the Feedback-to-Next-Frame WIR Boundary.
17.2 is now the Semantic Attractor / Export WIR Boundary target.
18.x is now Corpus / Vector / Scale Re-entry.
19.x is now WIR-guided Self-modification Proposal.
```

This keeps runtime decision or output-intent commitment separate from the first
controlled real output artifact, keeps closed-loop effect proof before WIR
operator runtime, and keeps corpus/vector/scale re-entry behind WIR incremental
operator and ingress-boundary proof. WIR is currently a verified structure
authority for output intent and 14.x real output artifact creation, not an
execution owner; 14.x has consumed the verified 13.x intent before opening real
output, 15.x has proved the first closed-loop effect, and 16.x has proved the
first bounded WIR operator-driven incremental update before external content
pressure is reintroduced.

## Trust Order

1. `weilan.agent_gate`
2. Module-specific verifier or smoke command
3. Machine-chain receipt
4. Directory README
5. Logs and historical stage notes
6. Old ready flags without current verifier support
