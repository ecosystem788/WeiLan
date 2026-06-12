# legacy — superseded code, do not import

Moved here 2026-06-11 during the 20.8 reorganization. These chains were built
with hand-authored signals and constant-flag receipts (see
WEILAN_AUDIT history); they are kept for design salvage only:

- `receipts/`, `agent_gate*.py` — old verification system (vacuous booleans).
- `percept_frame/ output/ feedback/ semantic_dynamics/` — 10.x-15.x chains.
- `memory/ runtime/ semantic_deposition/` — 19.x-20.x chains; salvage
  candidates: RecallSignatureV1 concept, adapter Protocol pattern (20.5),
  semantic candidate store design (19.x).
- `language_ingress_18x/` — 18.x mock ingress (bundle, carrier_builder,
  kernel_run, multi_step_kernel_run, wir_ingress).
- `wir_overbuild/` — wir modules importing legacy chains
  (coverage_expansion, dynamic_edge_evidence, trajectory_projection,
  incremental_operator_runtime, kernel_dynamics_projection).

Imports inside this tree are broken by design. Nothing here runs. The living
system is `weilan/` (organism) + `weilan/lab/` (exams and verifiers); run
`python -m weilan.lab.run_all` for the full regression suite.
