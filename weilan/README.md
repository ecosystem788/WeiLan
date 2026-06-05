# weilan

Main Python package for WeiLan.

## Layer Roles

```text
kernel              dynamics authority
wir                 structure expression and verifier
semantic_dynamics   adapter/readout over semantic carriers
runtime             side-effect-free control readout
memory              append-only trace, index, recall, bias handoff
percept_frame       verified frame read boundary
output              shadow readout and WIR-authorized intent
feedback            shadow feedback candidate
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
- WIR-authorized output intent is created; real output is not created.
- Corpus/vector/frontend are not connected by the core gate.
- Memory is a controlled trace/index/recall/bias handoff, not autonomous learning.
- WIR verifies structure and authorizes output intent, but does not yet execute
  as the primary runtime.
