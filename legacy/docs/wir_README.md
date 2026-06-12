# wir

WeiLan intermediate representation and structure carrier.

## Responsibility

WIR describes WeiLan structures as objects, relations, events, operators, guards,
states, and dumps. It is not a natural-language summary and not just Python
metadata.

WIR is the internal structure carrier for WeiLan. It carries what exists, how
objects relate, what process occurred, which operator was used, which guard was
checked, and what state or dump can be verified.

Runtime is not WIR. The target runtime should run and schedule verified WIR
operators. WIR supplies the structural language that runtime reads and schedules.

In the current verified stages, WIR is the structure expression, verification,
and bounded local-operator authority layer. 13.x output intent, 14.x real output
artifact, 15.x feedback-return diff, and 16.x short/family/slow/attractor
incremental update are sourced from verified WIR operator, event, and guard
evidence rather than from a bare runtime decision.

## Key Files

- `object.py`, `relation.py`, `event.py`, `operator.py`, `guard.py`: WIR item schemas.
- `state.py`: in-memory WIR state.
- `dump.py`: serializable WIR dump.
- `verifier.py`: structural verifier.
- `kernel_projection.py`: kernel-to-WIR sample projection.
- `kernel_dynamics_projection.py`: kernel dynamics projection.
- `incremental_operator_runtime.py`: 16.x bounded WIR incremental operator runtime proof.
- `coverage_expansion.py`: 17.0-17.close WIR coverage expansion / ingress boundary definitions from verified WIR evidence.
- `semantic_spine_*`: semantic dynamics to WIR spine.

## Current Implemented Role

- WIR has explicit object, relation, event, operator, guard, state, and dump schemas.
- WIR can verify registry shape, key/id alignment, reference closure, and guard pass state.
- WIR can carry kernel observation projections and verified handoff evidence.
- WIR can authorize output intent and real output artifact creation through operator/event/guard evidence.
- WIR can drive one bounded local short/family/slow/attractor incremental update path.
- WIR defines source, feedback, semantic export, corpus ingress, and vector evidence coverage boundaries through 17.close.

## Current Verifier Scope

`WirVerifier` currently checks:

- registry shape;
- registry key/id alignment for state;
- relation refs closed;
- event refs closed;
- event operator refs closed;
- operator guard refs closed;
- guards passed;
- dump structural validity through the same reference-closure path.

This is a structural verifier. It is not yet a full WIR type system or full WIR
runtime verifier.

## Needed Hardening

The next WIR hardening work should add:

- operator input/output object type checking;
- event input/output refs matched against operator type contracts;
- guard evidence refs rather than only `passed=True` booleans;
- q conservation contracts for WIR states that claim dynamics authority;
- relation strength and q range checks;
- object/operator/guard ontology and version registry;
- non-empty ready-state requirements where a receipt claims a WIR state is ready;
- negative fixtures proving invalid operator, event, guard, q, and type states fail.

## Current Hard Gates

- 16.close verifies a WIR state/dump diff for one short/family/slow/attractor local update.
- 17.0 verifies a WIR source-entry state/dump for later coverage expansion.
- 17.1 verifies the feedback-to-next-frame WIR boundary.
- 17.2 verifies semantic attractor/export WIR boundaries.
- 17.3 verifies corpus ingress WIR boundaries.
- 17.4 verifies vector score as bounded WIR evidence/pressure.
- 17.close verifies and gate-promotes the full 17.0-17.4 chain.

## Verify

```bash
python -m weilan.agent_gate
python -m weilan.receipts.wir_kernel
python -m weilan.receipts.wir_incremental_operator_runtime_16_close
python -m weilan.receipts.wir_coverage_expansion_17_0
python -m weilan.receipts.wir_coverage_expansion_17_1
python -m weilan.receipts.wir_coverage_expansion_17_2
python -m weilan.receipts.wir_coverage_expansion_17_3
python -m weilan.receipts.wir_coverage_expansion_17_4
python -m weilan.receipts.wir_coverage_expansion_17_close
```

## Upstream

Kernel observations, semantic projections, memory/runtime structures.

Future language / LLM ingress should enter WIR first as observation and ingress
objects, not as semantic bindings or runtime decisions.

## Downstream

Verified handoff envelope, output/feedback gates, WIR runtime expansion, and
future runtime scheduling of verified WIR operators.

13.x-16.x consume verified WIR operator/event/guard authority.

## Known Risks

WIR currently verifies structure, owns one bounded local incremental update, and
has a verified 17.close coverage expansion / ingress boundary. WIR operators do
not yet own full runtime execution, feedback controller authority, real
corpus/vector re-entry, scale re-entry, or self-modification.

The generic verifier is still thin. Until it checks operator type contracts,
guard evidence, q contracts, and ontology/version rules, WIR should not be
considered a complete WIR-runtime substrate.

## Current 20.4c WIR Trajectory Projection

WIR trajectory projection and DynamicEdgeEvidence are verified by receipt.
DynamicEdgeEvidence remains projection-layer evidence, not kernel-internal state.

- TrajectoryBundle WIR object created.
- HolderEvent WIR objects created.
- PressureStateSnapshot WIR objects created.
- SupportEvidence WIR objects created.
- DynamicEdgeEvidence WIR objects created.
- kernel internals not modified.

Verified by: `python -m weilan.receipts.wir_trajectory_projection_dynamic_edge_evidence_20_4c`

## Planned 20.4 trajectory WIR

20.4c will add WIR-verifiable trajectory structure:
- TrajectoryBundle
- HolderEvent
- PressureStateSnapshot
- SupportEvidence
- DynamicEdgeEvidence
- holder_succession
- pressure_direction
- support_direction
- trace_direction

DynamicEdgeEvidence is projection evidence, not kernel-internal state. WIR carries trajectory structure so semantic deposition reads trajectory evidence rather than final q.
