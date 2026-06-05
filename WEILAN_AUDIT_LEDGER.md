# WEILAN_AUDIT_LEDGER

Current as of 2026-06-05.

## A1 VoidGuard Must Be Pre-Competition

Status: fixed.

Evidence:

```bash
python -m weilan.agent_gate
```

Gate field:

```text
void_guard_prevents_invalid_holder = True
```

Code:

- `weilan/kernel/cycle.py`
- `weilan/kernel/step.py`

## A2 Collapse/Regroup Must Hard Block Invalid Distribution

Status: fixed.

Evidence:

```bash
python -m weilan.agent_gate
python -m weilan.kernel.kernel_smoke
```

Gate field:

```text
regroup_invalid_distribution_blocked = True
```

Code:

- `weilan/kernel/collapse_regroup_path.py`
- `weilan/semantic_dynamics/regroup_candidate.py`

## A3 WIR Verifier Must Check Reference Closure

Status: fixed for current WIR kernel sample and dump.

Evidence:

```bash
python -m weilan.agent_gate
python -m weilan.receipts.wir_kernel
```

Gate fields:

```text
wir_valid_state_passed = True
wir_dangling_relation_blocked = True
```

Code:

- `weilan/wir/verifier.py`
- `weilan/wir/kernel_projection.py`
- `weilan/receipts/wir_kernel.py`

## A4 Receipt Close Must Be Agent-Usable

Status: partially fixed.

`memory_5_close` was converted from recursive receipt reconstruction to one
machine sample chain. `runtime_memory_9_close` closes 9.0-9.3 from one 9.3
object chain and is covered by the main agent gate.

Evidence:

```bash
python -m weilan.agent_gate
python -m weilan.receipts.memory_5_close
python -m weilan.receipts.runtime_memory_9_close
```

Gate field:

```text
memory_5_close_machine_chain_ready = True
runtime_memory_9_close_ready = True
```

Code:

- `weilan/receipts/memory_5_close.py`
- `weilan/receipts/runtime_memory_9_close.py`

Remaining risk: other old close receipts may still be slow or overly declarative.

## A5 Anti-Monopoly Must See Cross-Cycle Repetition

Status: fixed at signal input level.

Evidence:

```bash
python -m weilan.agent_gate
```

Gate field:

```text
anti_monopoly_repeated_promotion_detected = True
```

Code:

- `weilan/runtime/bias_anti_monopoly.py`

Remaining risk: 9.close verifies the 9.0-9.3 candidate-layer loop, 10.x builds
the language-first percept frame carrying layer, 11.x opens output shadow, and
12.x opens feedback shadow as a next-round perturbation candidate only. 13.x
creates a WIR-authorized output intent only. The system still does not create a
real next-frame candidate, finalize runtime decisions, start runtime execution,
start feedback control, create real output, or prove a real closed-loop effect.

## A6 Main Chain Must Prove Mechanism Effect

Status: open planning guard.

Risk:

The project can drift into a mechanism preparation system or concept-field
system: many entries, bridges, shadows, handoffs, or named fields exist, but
they do not change downstream candidate selection, recall, competition,
collapse/regroup, output, or feedback paths.

Planning response:

`WEILAN_ROADMAP.md` keeps 12.x as feedback shadow, 13.x as output-intent gate,
and 14.x as real output gate, then inserts 15.x Closed Loop Effect Proof before
16.x WIR Incremental Operator Runtime Base. Corpus, vector, and scale re-entry
are deferred until after 17.x WIR ingress-boundary coverage, now planned as
18.x.

Evidence to require:

```text
feedback_captured_from_real_output = True
feedback_enters_next_frame = True
next_round_candidate_layer_changed = True
next_round_differs_from_baseline = True
feedback_overrides_competition = False
```

Verification target:

```bash
python -m weilan.receipts.closed_loop_effect_15_close
python -m weilan.agent_gate
```

## A7 Runtime Intent Must Bind Verified WIR Authority

Status: fixed for output intent gate; still open for runtime execution authority.

Risk:

Runtime could create an output intent or later execution path from its own
decision shell while WIR remains only a parallel verifier. That would leave the
modules conceptually connected but not actually governed by the same structure
authority.

Implementation response:

13.x Runtime Decision / Output Intent Gate binds output intent to verified WIR
operator, event, and guard references before 14.x real output can open. WIR
operators still do not own runtime execution in 13.x, but intent authority is
now WIR-sourced and blocked from direct runtime creation.

Evidence:

```text
intent_source_is_wir_operator = True
intent_source_wir_guard_refs_present = True
intent_source_wir_event_refs_present = True
operator_authority_verified = True
runtime_direct_intent_without_wir = False
runtime_execution_started = False
```

Verification target:

```bash
python -m weilan.receipts.runtime_decision_output_intent_gate_13_close
python -m weilan.agent_gate
```

## A8 External Content Must Wait For WIR Ingress Boundary

Status: open planning guard.

Risk:

Corpus, vector, or scale machinery could enter too early and become an external
controller. If retrieval results can bypass WIR, frame slices, and guards, the
system can regress into a text/vector-driven runtime instead of a WeiLan
structure-driven loop.

Planning response:

16.x is now WIR Incremental Operator Runtime Base, and 17.x is WIR Coverage
Expansion / Ingress Boundary. Real corpus/vector/scale re-entry is deferred to
18.x and must enter through WIR ingress objects, verified frame slices, and
bounded evidence or pressure.

Evidence to require:

```text
source_wir_incremental_operator_runtime_base_ready = True
source_wir_coverage_expansion_ready = True
corpus_enters_as_wir_object = True
corpus_enters_as_frame_slice = True
vector_enters_as_bounded_evidence = True
retrieval_bypasses_wir_guard = False
retrieval_bypasses_frame_guard = False
retrieval_directly_creates_output = False
```

Verification target:

```bash
python -m weilan.receipts.wir_coverage_expansion_17_close
python -m weilan.receipts.scale_reentry_18_close
python -m weilan.agent_gate
```
