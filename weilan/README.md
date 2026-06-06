# weilan

Main Python package for WeiLan.

## Layer Roles

```text
kernel              dynamics authority
wir                 structure expression, verifier, bounded operator runtime
semantic_dynamics   adapter/readout over semantic carriers
runtime             side-effect-free control readout
memory              append-only trace, index, recall, bias handoff, local update artifact
percept_frame       verified frame read boundary
output              shadow readout, WIR-authorized intent, real output artifact
feedback            shadow feedback candidate and closed-loop effect proof
receipts            machine evidence and compatibility receipts
```

`kernel` owns the bottom-level dynamics. Other layers may project, read, package, or hand off structure, but they do not redefine competition, collapse, or regroup.

## Agent Entry

Before module work, read:

```text
WEILAN_AGENT_CONTEXT.md
WEILAN_STATE.md
WEILAN_AUDIT_LEDGER.md
```

Then read only the README for the target module.

## Main Verification

```bash
python -m weilan.agent_gate
```

Supplemental checks:

```bash
python -m weilan.kernel.kernel_smoke
python -m weilan.receipts.wir_kernel
python -m weilan.receipts.semantic_dynamics_1_close
python -m weilan.receipts.memory_5_close
```

## Current Boundary

- Runtime execution is not started.
- WIR-authorized output intent, controlled real output artifact, first
  closed-loop candidate effect, one WIR-driven local incremental update, and
  the full 17.x WIR coverage expansion / ingress boundary are created and
  covered by the main gate.
- Corpus/vector/frontend are not connected by the core gate.
- Vector score is defined only as a bounded WIR evidence boundary, not as a
  connected vector store or retrieval path.
- Memory is a controlled trace/index/recall/bias handoff plus bounded local
  update artifact, not autonomous learning.
- WIR verifies structure and owns one bounded local incremental update path,
  plus source, feedback-to-next-frame, semantic attractor/export, corpus
  ingress, and vector evidence boundaries, but does not yet execute as the
  primary runtime.
