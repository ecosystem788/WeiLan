# runtime

Runtime layer and scheduler seed.

## Responsibility

Runtime is the WeiLan running and coordination layer in the long-form architecture.
Its target role is to schedule verified WIR operators, read their resulting events,
and decide which verified step should be attempted next.

The current implementation is an early readout seed of that target. It reads
verified structure and produces side-effect-free control decisions. It does not
currently execute the full system, own kernel dynamics, call external language
providers, write memory directly, or create semantic bindings.

The intended evolution is:

```text
verified WIR state -> runtime schedule proposal -> verified WIR operator dispatch
-> WIR event / receipt -> next runtime scheduling read
```

Runtime should become a WIR-authorized scheduler, not a direct Python super-controller.

## Key Files

- `control.py`: current read view, context, and side-effect-free decision seed.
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
- `scheduler_seed.py`: 18.6 side-effect-free runtime schedule proposal seed for
  the verified 18.2 / 18.4 / 18.5 WIR path.
- `semantic_pressure_read.py`: 19.6 runtime read boundary for semantic pressure.
- `semantic_pressure_influence.py`: 19.7 runtime influence candidate from semantic pressure.
- `semantic_pressure_decision_merge.py`: 20.0 decision merge boundary contract.
- `semantic_pressure_decision_baseline.py`: 20.1 pressure-unconsumed baseline decision candidate.
- `semantic_pressure_decision_adjustment.py`: 20.2 bounded pressure-adjusted candidate.
- `semantic_pressure_decision_merge_diff.py`: 20.3 merge diff / cap / anti-monopoly audit.

## Current Implemented Role

- Runtime can read verified structure.
- Runtime can build a control context.
- Runtime can emit a side-effect-free decision object.
- Runtime can participate in the 8.x and 9.x candidate-layer influence loop.
- Runtime participates in 13.x through 16.x only through WIR-authorized evidence paths.
- Runtime can now create a side-effect-free schedule proposal through 18.6,
  referencing verified WIR operators, guards, events, and input refs.
- Runtime can now host the 20.x semantic pressure decision-candidate boundary
  chain: semantic pressure may be consumed into a bounded adjusted candidate
  and audited by cap / anti-monopoly guards, but runtime decision finalization,
  execution, output, memory writes, semantic binding/attractor creation,
  corpus/vector, and self-modification remain closed.

## Target Role

Runtime should next grow into a scheduler for verified WIR operators. The first
scheduler shape should be proposal-based:

```text
RuntimeScheduleProposal
RuntimeScheduledStep
RuntimeOperatorQueue
RuntimeGuardedDispatchView
RuntimeDispatchReceipt
```

For language / LLM ingress, runtime should eventually schedule steps such as:

```text
observe_language_payload
build_language_ingress_wir_objects
build_language_derived_carriers
run_kernel_on_language_carriers
build_semantic_deposition_proposal
```

Each scheduled step should be backed by a WIR operator, guard, event, and receipt.
Runtime should not directly interpret LLM output, create carriers without WIR
admission, write memory, or create semantic attractors.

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
- 9.close verifies the 9.0-9.3 Runtime-Memory loop at candidate layer only.
- 13.close allows only a WIR-authorized output intent gate.
- 14.close allows only a WIR-authorized real output artifact.
- 15.close proves a feedback-return candidate diff after real output.
- 16.close proves WIR can drive one bounded local incremental update path.
- 18.6 creates a schedule proposal only; dispatch and execution remain closed.
- 18.close verifies the full mock language-observation-to-kernel chain; runtime
  still does not own direct execution authority.
- 20.close verifies pressure can enter only the candidate adjustment layer and
  remain audited; it does not create a decision merge candidate or final runtime
  decision.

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
python -m weilan.receipts.runtime_scheduler_seed_18_6
python -m weilan.receipts.frame_safe_language_observation_to_kernel_18_close
python -m weilan.receipts.semantic_pressure_chain_audit_close_19
python -m weilan.receipts.semantic_pressure_decision_merge_close_20
```

## Upstream

Verified WIR handoff and memory runtime-bias handoff.

Future upstream for scheduler work should be verified WIR operator queues and
language-ingress WIR events, not raw LLM provider objects.

## Downstream

Runtime-Memory 9.x close evidence, percept-frame control, and WIR-authorized
output intent / real output / closed-loop effect / incremental operator evidence.

Future downstream should be WIR dispatch receipts and module-local receipts for
language ingress, kernel language-carrier runs, and semantic deposition proposals.

## Known Risks

The current implementation is still a readout seed, not the full running layer.
The repeated-promotion detector depends on supplied history. 9.x is a
candidate-layer loop only. 13.x creates output intent, 14.x creates a controlled
real output artifact, 15.x proves a feedback-return candidate diff, and 16.x adds
one WIR-driven local incremental update path. 18.6 implements only the proposal
seed of runtime scheduling. Runtime dispatch, operator execution, full queue
ownership, real library observation adapters, memory writes, and self-modification
remain closed.

## Planned Mature LLM Library Adapter Boundary

Runtime may eventually接入成熟 LLM 库 as semantic signal providers through planned adapters:

- `SemanticEmbeddingAdapter`: generate embedding vectors from text spans using sentence-transformers
- `SemanticSimilarityAdapter`: compute cosine similarity between embedding vectors
- `SemanticTopKRecallAdapter`: retrieve top-k similar candidates from corpus

20.5 real embedding/similarity/top-k adapters are planned only after 20.4a-d. Runtime adapters must attach external signals to real occurrence/type carriers and bounded field_match/pressure, not to structural slots or semantic binding.

These adapters will provide bounded signals (embedding refs, similarity scores, candidate lists) to WeiLan kernel. External libraries must remain adapter-only; they cannot create semantic binding, write memory, or bypass kernel dynamics. WeiLan kernel retains full authority over semantic candidate creation, pressure generation, deposition proposals, source trace, competition, and decision boundaries.

First validation library: sentence-transformers
First validation model: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
