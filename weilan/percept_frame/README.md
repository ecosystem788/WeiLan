# percept_frame

Frame layer for primitive language sensation and the verified 10.x working-frame read boundary.

## Responsibility

The frame concept has two roles:

### 1. SensationFrame (planned for 18.x)

The primitive current-sensation frame. In the current text-only stage, it should
carry only the language/text sensation as a payload-ref-only quantum. It does
not carry tokenizer output, embedding output, retrieval output, parser output,
memory activation, semantic state, runtime state, or output residue. Those are
later observation evidence or working-frame slices.

### 2. PerceptFrame 10.x (currently implemented)

The verified working-frame / read-boundary layer. It carries current language
input, memory activation, semantic state, runtime state, and output residue as
grounded payload-ref-only slices. It exists so later output and feedback work
read through one verified frame boundary instead of scattered runtime, memory,
semantic, or output reads.

## Key Files

- `frame.py`: 10.x frame, slice, grounding, guard, and view objects.
- `weilan/receipts/percept_frame_10_close.py`: close receipt for the verified
  10.x read boundary.

## Frame Repositioning

- Current `PerceptFrame` class name is kept for compatibility with 10.x receipts
  and downstream output/feedback code.
- The implemented 10.x `PerceptFrame` should be understood as a WorkingFrame /
  ReadBoundaryFrame.
- The primitive sensation frame should be named `SensationFrame` in future
  implementation.
- Current text enters first as language sensation, not as external command,
  semantic truth, memory, runtime instruction, or output request.
- Library outputs are not sensation; tokenizer/embedding/retrieval/parser/LLM
  outputs are observation evidence over a sensation.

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

10.x is a verified working-frame read boundary, not the primitive sensation
layer. The primitive language-only SensationFrame is planned for 18.0.
