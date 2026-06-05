# feedback

Frame and shadow sourced feedback layer.

## Responsibility

The feedback layer records feedback shadow evidence from the verified output
readout shadow. In 12.x it creates a guarded next-round readiness perturbation
candidate. In 15.x it captures feedback from the verified real output artifact
and proves a next-round candidate diff. It does not start a feedback controller,
override competition, write memory, start runtime execution, or connect corpus,
vector, frontend, or scale.

## Key Files

- `shadow.py`: 12.x feedback shadow signal, guard, perturbation candidate, and
  view.
- `closed_loop_effect.py`: 15.x real-output feedback capture, next-frame entry,
  candidate diff, WIR diff, and view.
- `weilan/receipts/feedback_shadow_12_close.py`: close receipt for 12.x
  feedback shadow.
- `weilan/receipts/closed_loop_effect_15_close.py`: close receipt for 15.x
  closed-loop effect proof.

## Current Hard Gates

- 12.close may read only from `output_readout_shadow_11_close_ready` evidence.
- Feedback source must be the verified output shadow and its frame boundary.
- Feedback may create a next-round perturbation candidate, not a current runtime
  decision or real next-frame candidate.
- Feedback must not override competition.
- 13.x may read verified feedback shadow as one source for WIR-authorized output
  intent, and 14.x may create a controlled real output artifact from that
  verified intent. Runtime execution, feedback controller/capture, memory
  writes, corpus, vector, frontend, and scale remain closed.
- 15.close may capture feedback only from the verified 14.x real output
  artifact.
- Feedback may enter only the next verified frame/candidate boundary and must
  prove a candidate diff from baseline.
- 17.1 defines this feedback-to-next-frame path as a WIR boundary, not as a
  feedback controller or current-runtime mutation.
- Feedback controller, direct competition override, runtime execution, memory
  write, corpus, vector, frontend, and scale remain closed.

## Verify

```bash
python -m weilan.receipts.feedback_shadow_12_close
python -m weilan.receipts.closed_loop_effect_15_close
python -m weilan.receipts.wir_coverage_expansion_17_1
python -m weilan.agent_gate
```

## Upstream

Output Readout Shadow 11.close.

## Downstream

Verified WIR Incremental Operator Runtime Base 16.x, verified 17.1
feedback-to-next-frame WIR boundary, then remaining WIR Coverage Expansion /
Ingress Boundary 17.x.
