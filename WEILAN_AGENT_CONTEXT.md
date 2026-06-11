# WEILAN_AGENT_CONTEXT

This is the default entry document for agent work in this repository.

## Startup Protocol

1. Read this file first.
2. Read `WEILAN_STATE.md` for current truth.
3. Read `WEILAN_ROADMAP.md` if starting or reshaping a future stage.
4. Read `WEILAN_AUDIT_LEDGER.md` if the task touches known risks.
5. Read only the README for the target module.
6. Run `python -m weilan.agent_gate` before relying on current readiness.

Do not start from historical logs unless the task asks for history.

## Role Split

Engineering and code work is agent-owned. Development facilities should optimize for agent reading, editing, verification, and continuation. Human discussion controls project direction and bottom-level logic.

## Document Roles

- `WEILAN_AGENT_CONTEXT.md`: startup protocol and navigation.
- `WEILAN_STATE.md`: current verified state and open control gaps.
- `WEILAN_ROADMAP.md`: mutable future stage plan and promotion rules.
- `WEILAN_AUDIT_LEDGER.md`: audit issues, fixes, and verification evidence.
- `WEILAN_RESOURCE_MAP.md`: resource, corpus, checkpoint, and configuration map.
- Root theory files: theoretical source material only.
- Directory README files: module cards only.
- `logs/`: chronological stage notes only.
- `receipts/`: machine evidence and compatibility receipts.
- Code gates/verifiers: source of truth for readiness.

## Document Mutation Rules

- Planning changes go in `WEILAN_ROADMAP.md`.
- Verified current truth goes in `WEILAN_STATE.md`.
- Known issue status goes in `WEILAN_AUDIT_LEDGER.md`.
- Resource or configuration location changes go in `WEILAN_RESOURCE_MAP.md`.
- Historical process notes go in `logs/YYYYMMDD.md`.
- Module-local responsibility or verification notes go in the module README.
- Do not duplicate the same conclusion across README, logs, receipts, and state.
- When a roadmap stage becomes implementation, bind it to code, receipts, and
  gates, then summarize only the durable verified result in `WEILAN_STATE.md`.

## Primary Verification

```bash
python -m weilan.agent_gate
python -m weilan.kernel.kernel_smoke
python -m weilan.receipts.wir_kernel
python -m weilan.receipts.semantic_dynamics_1_close
python -m weilan.receipts.memory_5_close
python -m weilan.receipts.runtime_memory_9_close
python -m weilan.receipts.percept_frame_10_close
python -m weilan.receipts.output_readout_shadow_11_close
python -m weilan.receipts.feedback_shadow_12_close
python -m weilan.receipts.runtime_decision_output_intent_gate_13_close
python -m weilan.receipts.real_output_gate_14_close
python -m weilan.receipts.closed_loop_effect_15_close
python -m weilan.receipts.wir_incremental_operator_runtime_16_close
python -m weilan.receipts.wir_coverage_expansion_17_0
python -m weilan.receipts.wir_coverage_expansion_17_1
python -m weilan.receipts.wir_coverage_expansion_17_2
python -m weilan.receipts.wir_coverage_expansion_17_3
python -m weilan.receipts.wir_coverage_expansion_17_4
python -m weilan.receipts.wir_coverage_expansion_17_close
python -m weilan.receipts.semantic_pressure_chain_audit_close_19
python -m weilan.receipts.semantic_pressure_decision_merge_close_20
python -m weilan.receipts.occurrence_type_identity_chain_20_4a
python -m weilan.receipts.multi_step_language_carrier_kernel_run_20_4b
python -m weilan.receipts.wir_trajectory_projection_dynamic_edge_evidence_20_4c
python -m weilan.receipts.semantic_role_candidate_competition_deposition_gate_20_4d
python -m weilan.receipts.mature_llm_library_adapter_boundary_20_5
python -m weilan.receipts.small_semantic_corpus_validation_20_6
python -m weilan.receipts.semantic_deposition_audit_20_7
python -m weilan.receipts.semantic_trajectory_adapter_validation_close_20_4_20_7
```

The main gate is `weilan.agent_gate`. Historical receipt readiness is not enough unless the receipt is also backed by a current gate or verifier.

## Current Engineering Rule

Prefer a small vertical hardening slice:

```text
read contract
build or find counterexample
make hard gate fail on invalid state
run agent_gate
update state/audit docs only if the verified state changed
```

## Current Priority

Start from `WEILAN_ROADMAP.md` when choosing the next implementation stage.
Convert old receipts only when they block the next planned stage or the main
gate. Do not expand theory documents unless the bottom-level logic changes.
The current mainline starts from the verified 10.x percept-frame read boundary:
`percept_frame_10_close_ready = True` and the verified 11.x output shadow:
`output_readout_shadow_11_close_ready = True`, and the verified 12.x feedback
shadow: `feedback_shadow_12_close_ready = True`, plus the verified 13.x
WIR-authorized output intent gate:
`runtime_decision_output_intent_gate_ready = True`, and the verified 14.x real
output gate: `real_output_gate_ready = True`, plus the verified 15.x closed-loop
effect proof: `closed_loop_effect_ready = True`, plus the verified 16.x WIR
incremental operator runtime base:
`wir_incremental_operator_runtime_base_ready = True`, plus the verified 17.x
WIR coverage expansion / ingress boundary:
`wir_coverage_expansion_17_close_ready = True`. 17.0-17.4 are verified by
their receipts and 17.close is promoted into `weilan.agent_gate`. The next
implementation area is 18.x Frame-Safe Language Observation to Kernel. 18.0-18.6
and 18.close are now verified: sensation frame repositioning (18.0), language
observation bundle (18.1), WIR language ingress (18.2), language-derived carrier
builder (18.3), kernel run from language carriers (18.4), semantic deposition
proposal boundary (18.5), runtime scheduler seed (18.6), and the full mock chain
close (18.close). The verified chain is:
current text sensation -> SensationFrame -> LanguageObservationBundle -> WIR
language ingress -> language-derived carriers -> kernel transition evidence ->
semantic deposition proposal boundary -> runtime scheduler seed.
Library outputs must not be treated as primitive sensation or semantic authority
before kernel dynamics. Runtime execution, output, feedback controller, real
corpus/vector adapters, and self-modification remain closed.

The current mainline has verified 20.x Semantic Pressure Decision Merge Boundary by:
python -m weilan.receipts.semantic_pressure_decision_merge_close_20

20.x verifies:
19.7 semantic pressure runtime influence candidate
-> decision merge boundary
-> baseline decision candidate
-> bounded pressure-adjusted candidate
-> merge diff / cap / anti-monopoly audit
-> close verification.

It does not create a decision merge candidate, finalize runtime decision, start execution, create output, write stable semantic memory, create semantic binding/attractor, connect corpus/vector, or self-modify.

Next implementation area:
Semantic validation branch between 20.close and 21.x:
- 20.4a Occurrence-Type Identity Chain / Type Split Boundary, verified by named receipt
- 20.4b Multi-step Language Carrier Kernel Run, verified by named receipt
- 20.4c WIR Trajectory Projection / DynamicEdgeEvidence, verified by named receipt
- 20.4d Semantic Role Candidate Competition / Deposition Gate, verified by named receipt
- 20.5 Mature LLM Library Adapter Boundary, verified by named receipt, fake provider boundary only
- 20.6 Small Semantic Corpus Validation, verified by named receipt, controlled corpus 42 samples
- 20.7 Semantic Deposition Audit, verified by named receipt
- 20.4-20.7 close-hardening, verified by aggregate named receipt
- 21.x Decision Merge Candidate, planned (after 20.4-20.7 verification)

The next implementation area should be chosen after reviewing WEILAN_ROADMAP.md. Do not start 21.x until explicitly selected.

Current route:
20.close
-> 20.4a Occurrence-Type Identity Chain / Type Split Boundary [verified]
-> 20.4b Multi-step Language Carrier Kernel Run [verified]
-> 20.4c WIR Trajectory Projection / DynamicEdgeEvidence [verified]
-> 20.4d Semantic Role Candidate Competition / Deposition Gate [verified]
-> 20.5 Mature LLM Library Adapter Boundary [verified]
-> 20.6 Small Semantic Corpus Validation [verified]
-> 20.7 Semantic Deposition Audit [verified]
-> 20.4-20.7 close-hardening [verified]
-> 21.x Decision Merge Candidate

首选库：sentence-transformers
首选模型：sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
