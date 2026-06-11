# semantic_deposition

Semantic deposition is the boundary between kernel-mediated language evidence
and memory-side semantic candidates.

18.5 creates `SemanticDepositionProposal` only. It does not create stable
semantic identity, semantic binding, semantic attractor, memory write, runtime
execution, or output.

19.x extends this path into memory-side semantic deposition:
proposal -> memory admission -> candidate record -> candidate store/index ->
strengthening -> recall -> weak semantic pressure.

19.0 remains admission-only and does not create stable semantic binding or
attractor.

## Semantic deposition must read trajectory evidence

Semantic deposition does not read final q alone. It must read WIR trajectory evidence.

## Current 20.4d

- role candidates are carriers:
  - modifies
  - asserts_property_of
  - agent_of
  - patient_of
  - type_of
  - unknown_or_defer
- rules generate candidates and initial evidence only; competition decides winner.
- initial_q uses dynamic_score, source_order_score, trajectory_score, recurrence_score.
- in early 20.4d, trajectory_score and recurrence_score may be 0.0; mark this as COARSE_COMPETITION_NOTE.
- always include unknown_or_defer_relation.
- winner_margin = top1.q - top2.q.
- winner_margin_avg is diagnostic only.
- proposal gate requires trajectory_step_count >= 3, dynamic evidence, role competition complete, candidate_count >= 2, winner_margin_top2 >= 0.10, and no external authority direct binding.
- memory candidate gate creates RecallSignatureV1:
  - signature_version
  - surface_form
  - active_type_ref
  - winner_role_candidate_key
  - dynamic_edge_type
  - context_feature_hash
  - trajectory_snapshot_ref
  - source_lineage_ref
- role outcome refs append to TrajectorySignature.derived_extensions only. Do not modify raw_context_features or raw_dynamic_refs.
- no stable semantic binding or attractor here.
- role-slot competition verified: correct winner wins, wrong-role candidate exists and loses, unknown_or_defer exists and loses.
- negative path audit (20.7): missing DynamicEdgeEvidence fails, missing competition outcome fails, insufficient winner margin fails, missing wrong-role candidate fails, external similarity direct binding fails.

Verified by: `python -m weilan.receipts.semantic_role_candidate_competition_deposition_gate_20_4d`
Verified by: `python -m weilan.receipts.semantic_deposition_audit_20_7`
