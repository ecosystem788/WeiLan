# WEILAN_RESOURCE_MAP

Current as of 2026-06-11.

This file maps repository resources and configuration-like artifacts for agent
work. It is not a readiness proof. Current truth still comes from
`WEILAN_STATE.md`, `WEILAN_ROADMAP.md`, and gates/verifiers.

## Resource Trust Rule

- Code and gates define current executable truth.
- Roadmap defines planned work.
- Corpus, checkpoints, and historical artifacts are inputs or evidence only when
  a current verifier explicitly uses them.
- Do not infer current readiness from old checkpoint or corpus manifests.

## Root Control Documents

```text
WEILAN_AGENT_CONTEXT.md   startup protocol, document routing, mutation rules
WEILAN_STATE.md           current verified state and next mainline pointer
WEILAN_ROADMAP.md         mutable future stage plan
WEILAN_AUDIT_LEDGER.md    audit findings and fix evidence
REPOSITORY_TREE.md        generated repository tree snapshot
logs/                     chronological notes
```

## Theory Sources

```text
元寂计划.md
WIR.md
关于微澜内核的讨论.txt
```

Use these as theory source material. Do not treat them as implementation status.

## Executable Package

```text
weilan/
weilan/agent_gate.py
weilan/kernel/
weilan/wir/
weilan/semantic_dynamics/
weilan/runtime/
weilan/memory/
weilan/percept_frame/
weilan/receipts/
```

Primary gate:

```bash
python -m weilan.agent_gate
```

Important module checks:

```bash
python -m weilan.kernel.kernel_smoke
python -m weilan.receipts.wir_kernel
python -m weilan.receipts.semantic_dynamics_1_close
python -m weilan.receipts.memory_5_close
python -m weilan.receipts.runtime_memory_trace_write_9_0
python -m weilan.receipts.runtime_memory_same_trace_recall_9_1
python -m weilan.receipts.runtime_memory_derived_bias_handoff_9_2
python -m weilan.receipts.runtime_memory_loop_influence_9_3
python -m weilan.receipts.runtime_memory_9_close
python -m weilan.receipts.percept_frame_10_0
```

## Receipt Resources

```text
weilan/receipts/
```

Receipts are machine evidence and compatibility shims. Prefer receipts that
export direct sample builders and are covered by `weilan.agent_gate` or a named
verifier.

Known converted close chain:

```text
weilan/receipts/memory_5_close.py
```

Known current runtime bias chain:

```text
runtime_bias_6_close.py
runtime_bias_7_close.py
runtime_bias_next_decision_influence_8_0.py
```

8.x close evidence is the 8.0 receipt plus `weilan.agent_gate`; no separate
8.close receipt is currently planned.

Known current runtime-memory chain:

```text
runtime_memory_trace_write_9_0.py
runtime_memory_same_trace_recall_9_1.py
runtime_memory_derived_bias_handoff_9_2.py
runtime_memory_loop_influence_9_3.py
runtime_memory_9_close.py
```

9.0 writes one verified runtime influence trace into an internal append-only
memory store. It does not use external persistence and does not start recall or
derived bias return.

9.1 recalls that same trace by exact `source_runtime_trace_id`. It does not
return a derived bias to runtime and does not influence a next-decision
candidate.

9.2 packages the same-trace recall candidate as a capped derived bias handoff
for the next runtime read. It still does not influence a next-decision
candidate, finalize a runtime decision, start runtime execution, write memory
again, or create output.

9.3 lets runtime read that derived bias handoff and influence only a
next-decision candidate under guard and cap checks.

9.close aggregates 9.0 through 9.3 as the current Runtime-Memory minimal-loop
close evidence. It keeps external persistence, runtime decision finalization,
runtime execution, repeat memory write, output, corpus, vector, and frontend
closed.

Current semantic pressure chain 19.x:

weilan/receipts/semantic_deposition_memory_admission_19_0.py
weilan/receipts/semantic_memory_candidate_record_19_1.py
weilan/receipts/semantic_candidate_store_index_19_2.py
weilan/receipts/semantic_candidate_strengthening_19_3.py
weilan/receipts/semantic_candidate_recall_probe_19_4.py
weilan/receipts/semantic_pressure_candidate_19_5.py
weilan/receipts/semantic_pressure_runtime_read_19_6.py
weilan/receipts/semantic_pressure_runtime_influence_19_7.py
weilan/receipts/semantic_pressure_chain_audit_close_19.py

Verification:
python -m weilan.receipts.semantic_pressure_chain_audit_close_19

10.0 creates the minimum language-first percept frame carrying layer. It carries
language input, memory activation, semantic state, runtime state, and output
residue as payload-ref-only slices, and keeps next-frame candidate creation,
output readout, feedback control, runtime execution, memory writes, output,
corpus, vector, and frontend closed.

## Forward Stage Resource Notes

Current forward route:

```text
10.x Language-First Percept Frame
11.x Output Readout Shadow
12.x Feedback Shadow
13.x Runtime Decision / Output Intent Gate
14.x Real Output Gate
15.x Closed Loop Effect Proof
16.x WIR Incremental Operator Runtime Base
17.x WIR Coverage Expansion / Ingress Boundary
18.x Frame-Safe Language Observation to Kernel
19.x Semantic Deposition Memory / Semantic Pressure Chain (verified)
20.x Semantic Pressure Decision Merge Boundary (verified by named close receipt)
20.4a Occurrence-Type Identity Chain / Type Split Boundary (verified)
20.4b Multi-step Language Carrier Kernel Run (verified)
20.4c WIR Trajectory Projection / DynamicEdgeEvidence (verified)
20.4d Semantic Role Candidate Competition / Deposition Gate (verified)
20.5 Mature LLM Library Adapter Boundary (verified, fake provider boundary only)
20.6 Small Semantic Corpus Validation (verified, controlled corpus 42 samples)
20.7 Semantic Deposition Audit (verified)
20.4-20.7 close-hardening (verified by aggregate named receipt)
21.x Decision Merge Candidate (planned, after 20.4-20.7 verification)
```

Memory:
weilan/memory/semantic_candidate.py
weilan/memory/semantic_candidate_store.py
weilan/memory/semantic_candidate_strengthening.py
weilan/memory/semantic_candidate_recall.py
weilan/memory/semantic_pressure_candidate.py

Runtime:
weilan/runtime/semantic_pressure_read.py
weilan/runtime/semantic_pressure_influence.py
weilan/runtime/semantic_pressure_decision_merge.py
weilan/runtime/semantic_pressure_decision_baseline.py
weilan/runtime/semantic_pressure_decision_adjustment.py
weilan/runtime/semantic_pressure_decision_merge_diff.py

agent_gate_latest.py currently covers an older early 19.x slice only and is not the current 19.x close verifier. Use semantic_pressure_chain_audit_close_19 for 19.x until gate policy is redesigned.

The key planning adjustment is that runtime decision or output-intent
commitment is now separate from real output side effects. The full 18.x mock
chain is now verified through 18.close. 19.x extends this path into memory-side
semantic deposition: proposal -> memory admission -> candidate record ->
store/index -> strengthening -> recall -> weak pressure.

19.x uses `semantic_deposition/proposal.py` as upstream and memory-side modules
as downstream. Existing `memory/semantic.py` contains stable semantic binding /
attractor / export schemas, but 19.0 must not directly create stable semantic
binding or attractor. Existing 5.x memory commit/recall modules are reference
patterns for guarded append-only memory and recall, not direct substitutes for
semantic deposition memory.

Current semantic pressure decision merge chain 20.x:

Runtime:
weilan/runtime/semantic_pressure_decision_merge.py
weilan/runtime/semantic_pressure_decision_baseline.py
weilan/runtime/semantic_pressure_decision_adjustment.py
weilan/runtime/semantic_pressure_decision_merge_diff.py

Receipts:
weilan/receipts/semantic_pressure_decision_merge_boundary_20_0.py
weilan/receipts/semantic_pressure_decision_baseline_20_1.py
weilan/receipts/semantic_pressure_decision_adjustment_20_2.py
weilan/receipts/semantic_pressure_decision_merge_diff_20_3.py
weilan/receipts/semantic_pressure_decision_merge_close_20.py

Verification:
python -m weilan.receipts.semantic_pressure_decision_merge_close_20

Current semantic trajectory adapter validation resources:

Language ingress:
weilan/language_ingress/occurrence_carrier.py
weilan/language_ingress/type_carrier.py
weilan/language_ingress/symbolic_field_match.py
weilan/language_ingress/multi_step_kernel_run.py

WIR:
weilan/wir/trajectory_projection.py
weilan/wir/dynamic_edge_evidence.py

Semantic deposition:
weilan/semantic_deposition/role_candidate.py
weilan/semantic_deposition/role_competition.py
weilan/semantic_deposition/deposition_gate.py
weilan/semantic_deposition/recall_signature.py
weilan/semantic_deposition/small_corpus_validation.py
weilan/semantic_deposition/deposition_audit.py

Runtime adapters:
weilan/runtime/semantic_embedding_adapter.py
weilan/runtime/semantic_similarity_adapter.py
weilan/runtime/semantic_topk_recall_adapter.py

Corpus:
corpus/controlled_small_semantic_corpus_20_6/

Receipts:
weilan/receipts/occurrence_type_identity_chain_20_4a.py
weilan/receipts/multi_step_language_carrier_kernel_run_20_4b.py
weilan/receipts/wir_trajectory_projection_dynamic_edge_evidence_20_4c.py
weilan/receipts/semantic_role_candidate_competition_deposition_gate_20_4d.py
weilan/receipts/mature_llm_library_adapter_boundary_20_5.py
weilan/receipts/small_semantic_corpus_validation_20_6.py
weilan/receipts/semantic_deposition_audit_20_7.py
weilan/receipts/semantic_trajectory_adapter_validation_close_20_4_20_7.py

Planned pre-20.5 trajectory semantics foundation resources (now verified):

Language ingress modules (verified):
weilan/language_ingress/occurrence_carrier.py
weilan/language_ingress/type_carrier.py
weilan/language_ingress/symbolic_field_match.py
weilan/language_ingress/multi_step_kernel_run.py

WIR modules (verified):
weilan/wir/trajectory_projection.py
weilan/wir/dynamic_edge_evidence.py

Semantic deposition modules (verified):
weilan/semantic_deposition/role_candidate.py
weilan/semantic_deposition/role_competition.py
weilan/semantic_deposition/deposition_gate.py
weilan/semantic_deposition/recall_signature.py

20.4 receipts (verified):
weilan/receipts/occurrence_type_identity_chain_20_4a.py
weilan/receipts/multi_step_language_carrier_kernel_run_20_4b.py
weilan/receipts/wir_trajectory_projection_dynamic_edge_evidence_20_4c.py
weilan/receipts/semantic_role_candidate_competition_deposition_gate_20_4d.py

Note: 20.5 embedding/similarity/top-k adapters attach to real occurrence/type carriers after 20.4d. They do not attach to the old structural carrier slots.

Current semantic validation branch resources (verified):

Libraries:
sentence-transformers
numpy cosine similarity
FAISS later

Adapters (verified):
weilan/runtime/semantic_embedding_adapter.py
weilan/runtime/semantic_similarity_adapter.py
weilan/runtime/semantic_topk_recall_adapter.py

Receipts (verified):
weilan/receipts/mature_llm_library_adapter_boundary_20_5.py
weilan/receipts/small_semantic_corpus_validation_20_6.py
weilan/receipts/semantic_deposition_audit_20_7.py

Corpus (verified):
30 到 100 条小文本语义验证集。

## Corpus Resources

```text
corpus/
corpus/README.md
```

Corpus is perturbation and scale material. It is not loaded by the current core
gate unless a corpus-specific task asks for it.

Current visible corpus configuration and manifests:

```text
corpus/controlled_corpus_12_0/generation_config.json
corpus/controlled_corpus_12_0/controlled_corpus_manifest.json
corpus/controlled_corpus_audit_12_1/controlled_corpus_audit_manifest.json
corpus/controlled_scale_ingestion_12_2/controlled_scale_ingestion_manifest.json
corpus/controlled_scale_compact_recall_12_3/controlled_scale_compact_recall_manifest.json
corpus/controlled_scale_dynamics_semantic_12_4/controlled_scale_dynamics_semantic_manifest.json
corpus/controlled_scale_stress_12_5/controlled_scale_stress_manifest.json
```

Current visible corpus generators:

```text
corpus/CONTROLLED-CORPUS-GENERATOR-12.0.2.py
corpus/CONTROLLED-CORPUS-AUDIT-12.1.1.py
corpus/CONTROLLED-SCALE-INGESTION-12.2.py
corpus/CONTROLLED-SCALE-COMPACT-RECALL-12.3.2.py
corpus/CONTROLLED-SCALE-DYNAMICS-SEMANTIC-12.4.py
corpus/CONTROLLED-SCALE-STRESS-12.5.py
```

## Checkpoint Resources

```text
checkpoints/
checkpoints/multi_shard_growth_1/
```

Checkpoints are historical runtime, scale, storage, vector, and long-run
artifacts. They are not current execution authority.

Top-level checkpoint manifest pattern:

```text
checkpoints/multi_shard_growth_1/*/weilan_runtime_checkpoint_manifest.json
```

Common checkpoint subresources:

```text
catalog/*_catalog.json
catalog/*_manifest.json
compact/*/*_manifest.json
incremental/*/weilan_runtime_checkpoint_manifest.json
runtime_direct_deepening/*/*_summary.json
runtime_direct_deepening/*/*_receipt.json
runtime_direct_deepening/*/*_handoff.json
vector/*/*_manifest.json
```

Use checkpoint files only when the task is explicitly about historical runtime,
scale, vector, corpus, storage, or replay behavior.

## Archives And Backups

```text
_archive_unused/
微澜过程代码文件备份/
```

These are not active source paths unless a task explicitly asks for archaeology
or recovery.

## Local Tooling

```text
generate_repo_tree.py
convert_docx.py
```

No `pyproject.toml`, `requirements.txt`, or `package.json` dependency manifest
was found in the current repository root scan. Current verification commands run
directly with Python module execution from the repository root.

## Ignored Generated Files

```text
__pycache__/
```

Generated Python caches may appear under `weilan/` and subpackages. Do not treat
them as source changes.
