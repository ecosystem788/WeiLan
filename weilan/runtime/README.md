# runtime

Side-effect-free control readout layer.

## Responsibility

Runtime reads verified structure and produces control decisions. It does not own kernel dynamics and does not execute side effects in the current state.

## Key Files

- `control.py`: runtime boundary, read view, context, decision.
- `bias_read.py`: memory bias read side channel.
- `bias_consume.py`: bias prior.
- `bias_trace.py`: decision-side trace.
- `bias_priority.py`, `bias_ranking.py`, `bias_selector_preview.py`: weak ranking path.
- `bias_selector_adoption.py`, `bias_adoption_trace.py`: weak adoption and trace.
- `bias_anti_monopoly.py`: anti-monopoly signal/guard/view.
- `bias_pressure_candidate.py`, `bias_multi_cycle_dry_run.py`: pressure candidate and dry carry.
- `bias_next_decision_influence.py`: guarded 8.0 pressure influence on a next-decision candidate.
- `memory_trace_write.py`: 9.0 runtime trace and guarded write intent for memory.
- `memory_loop_influence.py`: 9.3 runtime read of derived memory bias and candidate-only influence.

## Current Hard Gates

- Runtime execution is not started.
- Runtime decisions are side-effect-free.
- Memory bias cannot override decision or guard.
- Anti-monopoly can detect repeated promotion when prior adoption traces are supplied.
- `memory_activation_light_pressure` can change a next-decision candidate under
  anti-monopoly and cap checks without finalizing a runtime decision.
- Runtime may create a guarded memory write intent from the 8.0 influence trace,
  but still cannot start execution, perform recall, return derived bias, or
  create output.
- Runtime may read a 9.2 derived bias handoff and use it only to influence a
  9.3 next-decision candidate under guard and cap checks.
- 9.close verifies the 9.0-9.3 Runtime-Memory loop at candidate layer only;
  runtime decision finalization, runtime execution, repeat memory write, output,
  corpus, vector, and frontend remain closed.
- 13.close allows only a WIR-authorized output intent gate. Runtime direct
  intent without WIR authority, runtime decision finalization, and runtime
  execution remain closed.
- 14.close allows only a WIR-authorized real output artifact. Runtime direct
  output without intent, runtime decision finalization, runtime execution,
  memory writes, and feedback capture remain closed.
- 15.close proves a feedback-return candidate diff after real output, but still
  does not grant runtime decision finalization, runtime execution, or memory
  writes.
- 16.close proves WIR can drive one bounded local incremental update path, but
  still does not grant full runtime execution or runtime decision finalization.

## Verify

```bash
python -m weilan.agent_gate
python -m weilan.receipts.runtime_bias_anti_monopoly_guard_7_3
python -m weilan.receipts.runtime_bias_next_decision_influence_8_0
python -m weilan.receipts.runtime_memory_trace_write_9_0
python -m weilan.receipts.runtime_memory_same_trace_recall_9_1
python -m weilan.receipts.runtime_memory_derived_bias_handoff_9_2
python -m weilan.receipts.runtime_memory_loop_influence_9_3
python -m weilan.receipts.runtime_memory_9_close
python -m weilan.receipts.runtime_decision_output_intent_gate_13_close
python -m weilan.receipts.real_output_gate_14_close
python -m weilan.receipts.closed_loop_effect_15_close
python -m weilan.receipts.wir_incremental_operator_runtime_16_close
```

## Upstream

Verified WIR handoff and memory runtime-bias handoff.

## Downstream

Runtime-Memory 9.x close evidence, percept-frame control, and WIR-authorized
output intent / real output / closed-loop effect / incremental operator
evidence.

## Known Risks

The repeated-promotion detector currently depends on supplied history. 9.x is a
candidate-layer loop only; it does not grant runtime execution, output, external
persistence, corpus, vector, or frontend authority.
13.x creates output intent, 14.x creates a controlled real output artifact, and
15.x proves a feedback-return candidate diff under WIR authority only. 16.x
adds one WIR-driven local incremental update path. None of these stages grants
full runtime execution.
