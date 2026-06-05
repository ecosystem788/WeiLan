# corpus

Input material and corpus experiment artifacts.

## Responsibility

Corpus provides perturbation material, generated records, manifests, and scale/audit artifacts. It is not a source of kernel authority.

## Use When

- Testing ingestion or scale behavior.
- Building future percept-frame input slices.
- Auditing synthetic data structure.

## Do Not Use As

- Proof of theory.
- Kernel control logic.
- WIR verifier source of truth.
- Memory authority.

## Boundary

Core gate commands do not load corpus unless a corpus-specific task asks for it.
