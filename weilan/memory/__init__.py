"""WeiLan memory organ (M3): persistent semantic deposition.

Winners of slot competitions deposit here as records with three properties
the rest of the system can hold it to: identity (content tuple — never a
ref string), lineage (every record traces to the sentences and competitions
that earned it), and strength (margin-weighted accumulation over repeated
wins). The store is the system's own state: it may be read and written by
this organ, but corpus annotation fields must never appear inside it —
machine-checked by the M3a verifier.

The on-disk store is a rebuildable artifact (memory_store/, gitignored).
"""
