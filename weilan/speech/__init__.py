"""WeiLan speech organ (M5): answers read out of deposited structure.

The mouth does not generate — it retrieves. Every answer is a deposition
record the organism actually earned, carried with its full lineage
(source sentences, slots, margins), its strength, its source count and
its recurrence-gate status. An empty hit is an honest abstention, never
a guess. Lineage is also the join mechanism: "who bit the human" is the
intersection of the biter's sentences with the sentences where the human
was bitten — provenance as query, not just audit.

This package reads the organism's own stores only; annotation fields
never enter, and nothing here ever calls a generative model.
"""
