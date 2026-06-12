"""WeiLan runtime organ (M4): the frame stream — a continuous life loop.

The scheduler walks a sentence stream one frame at a time: observe
(tokenize, profile), compete (slot competition under prefix-only
recurrence), deposit (winners into the persistent stores), recluster
types on a declared cadence. Everything the stream knows lives in the
persistent stores — a cold restart from disk must continue the life
bit-for-bit (verified by the M4a checks).

Prefix honesty is the contract: frame n may use observations 1..n and
corroboration 1..n-1, never the future. The old weilan.runtime that once
lived here moved to legacy/ at the three-zone reorganization; this
package is its reborn, audited successor and shares nothing with it.
"""
