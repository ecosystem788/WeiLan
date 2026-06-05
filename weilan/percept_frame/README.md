# percept_frame

Language-first percept frame carrying layer.

## Responsibility

The percept frame layer carries current language input, memory activation,
semantic state, runtime state, and output residue as slices of one frame. It is
the shared read boundary for later output and feedback work.

## Key Files

- `frame.py`: 10.x frame, slice, grounding, guard, and view objects.
- `weilan/receipts/percept_frame_10_close.py`: close receipt for the verified
  10.x read boundary.

## Current Hard Gates

- 10.0 frame slices are payload-ref-only.
- The frame preserves current-frame participation and competition loop state.
- Memory activation may enter the frame only within budget.
- Memory bias must not block the current frame or force the next frame.
- 10.1 grounds language input as a current-frame difference, not a command or
  output request.
- 10.2 grounds memory activation as a frame-local historical trace, not an
  external database value or controller.
- 10.3 grounds semantic state as frame-local semantic context, not external
  truth, corpus, vector, or runtime decision authority.
- 10.4 grounds runtime state as a frame-local runtime candidate trace, not a
  decision, execution instruction, output intent, or candidate mutation.
- 10.5 grounds output residue as an empty frame residue boundary, not output
  readout, shadow readout, output intent, feedback, or real output.
- 10.close requires future output to read through the frame and blocks scattered
  runtime, memory, semantic, or output reads.
- Output readout, feedback control, runtime decision finalization, runtime
  execution, memory writes, output creation, corpus, vector, and frontend remain
  closed.

## Verify

```bash
python -m weilan.receipts.percept_frame_10_close
python -m weilan.agent_gate
```

## Upstream

Runtime-Memory 9.close candidate-layer loop evidence.

## Downstream

Output readout shadow and feedback shadow.

## Known Risks

10.x closes the read boundary only. It does not start output shadow, create a
next-frame candidate, create output intent, create real output, or execute
runtime decisions.
