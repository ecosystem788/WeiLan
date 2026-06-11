# language_ingress

Language ingress module.

## Responsibility

language_ingress turns primitive language sensation and observation evidence into traceable language carriers.

## Current implemented

- `bundle.py`: LanguageObservationBundle for 18.1
- `wir_ingress.py`: WIR language ingress objects for 18.2
- `carrier_builder.py`: language-derived carrier builder for 18.3
- `kernel_run.py`: kernel run from language carriers for 18.4

These support the 18.x mock chain using structural carrier slots.

## Current 20.4a

- `occurrence_carrier.py`: LanguageOccurrenceCarrier carries surface_form, sentence_context_refs, provisional_type_ref, raw_trajectory_signature.
- `type_carrier.py`: ProvisionalTypeCarrier accumulates trajectory_signatures, split_candidate, split_closed, child_type_refs.
- `symbolic_field_match.py`: symbolic weighted Jaccard over context_carrier_keys, offset_pattern, adjacency_pattern, source_span_refs.
- instance_of(occurrence -> provisional_type) is a WIR relation.
- split detection uses symbolic weighted Jaccard only, no embedding.
- 0.45 / 0.20 / 0.25 thresholds are CALIBRATION_PARAM, not theoretical constants.
- split uses forward cutoff, not retrospective relabeling.

Verified by: `python -m weilan.receipts.occurrence_type_identity_chain_20_4a`

## Current 20.4b

- `multi_step_kernel_run.py`: creates at least 3-step trajectory data.
- stable-support trajectory sample verified.
- holder-switch trajectory sample verified.
- support/pressure/q_history non-trivial change verified.
- q conservation verified across steps.

Verified by: `python -m weilan.receipts.multi_step_language_carrier_kernel_run_20_4b`

## Boundary

- no semantic role competition here
- no stable memory
- no embedding
