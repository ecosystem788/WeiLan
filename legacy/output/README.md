# output

Frame-sourced output shadow and intent layer.

## Responsibility

The output layer creates shadow readout evidence from the verified percept frame
boundary, a 13.x WIR-authorized output intent, and a 14.x controlled internal
real output artifact. It does not start runtime execution, write memory, start
feedback control, read corpus or vector stores, reconnect scale, or start
frontend side effects. Feedback capture and closed-loop effect proof live in the
feedback layer.

## Key Files

- `readout_shadow.py`: 11.x frame-sourced shadow readout objects, guard, and
  view.
- `intent_gate.py`: 13.x WIR-authorized output intent source bundle, authority,
  intent, and view.
- `real_output_gate.py`: 14.x WIR-authorized real output source bundle, guard,
  artifact, and view.
- `weilan/receipts/output_readout_shadow_11_close.py`: close receipt for the
  verified 11.x shadow read boundary.
- `weilan/receipts/runtime_decision_output_intent_gate_13_close.py`: close
  receipt for the verified 13.x output intent gate.
- `weilan/receipts/real_output_gate_14_close.py`: close receipt for the
  verified 14.x real output artifact gate.

## Current Hard Gates

- 11.close may start a shadow readout only from `percept_frame_10_close_ready`.
- The shadow readout source must be the verified percept frame boundary.
- Shadow evidence may carry only payload refs from grounded frame slices.
- Direct scattered runtime, memory, semantic, or output reads are blocked.
- 13.close may create an output intent only from verified frame, output shadow,
  feedback shadow, and WIR operator/event/guard authority.
- Direct runtime output intent without WIR authority is blocked.
- 14.close may create a real output artifact only from verified 13.x output
  intent evidence.
- Direct runtime output without a WIR-authorized intent is blocked.
- Runtime execution, feedback control, memory writes, corpus, vector, frontend,
  and scale re-entry remain closed.

## Verify

```bash
python -m weilan.receipts.output_readout_shadow_11_close
python -m weilan.receipts.runtime_decision_output_intent_gate_13_close
python -m weilan.receipts.real_output_gate_14_close
python -m weilan.agent_gate
```

## Upstream

Percept Frame 10.close read boundary, Output Readout Shadow 11.close, Feedback
Shadow 12.close, and WIR authority.

## Downstream

Verified Closed Loop Effect Proof 15.x, verified WIR Incremental Operator
Runtime Base 16.x, then WIR Coverage Expansion / Ingress Boundary 17.x.
