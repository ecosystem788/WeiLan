# feedback

Frame and shadow sourced feedback layer.

## Responsibility

The feedback layer records feedback shadow evidence from the verified output
readout shadow. In 12.x it creates a guarded next-round readiness perturbation
candidate. It does not start a feedback controller, change the current runtime
candidate, override competition, create output intent, create real output, write
memory, start runtime execution, or connect corpus, vector, or frontend.

## Key Files

- `shadow.py`: 12.x feedback shadow signal, guard, perturbation candidate, and
  view.
- `weilan/receipts/feedback_shadow_12_close.py`: close receipt for 12.x
  feedback shadow.

## Current Hard Gates

- 12.close may read only from `output_readout_shadow_11_close_ready` evidence.
- Feedback source must be the verified output shadow and its frame boundary.
- Feedback may create a next-round perturbation candidate, not a current runtime
  decision or real next-frame candidate.
- Feedback must not override competition.
- 13.x may read verified feedback shadow as one source for WIR-authorized output
  intent. Real output, runtime execution, feedback controller, memory writes,
  corpus, vector, and frontend remain closed.

## Verify

```bash
python -m weilan.receipts.feedback_shadow_12_close
python -m weilan.agent_gate
```

## Upstream

Output Readout Shadow 11.close.

## Downstream

Verified Runtime Decision / Output Intent Gate 13.close.
