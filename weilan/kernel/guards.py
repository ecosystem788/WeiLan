"""WeiLan kernel: guard schemas."""

from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class VoidBoundaryCheck:
    """Three-part boundary for blocking non-carried stabilization."""

    has_carrier: bool
    has_difference: bool
    has_transfer_effect: bool
    passed: bool


class VoidGuard:
    """Block stabilization without carrier, difference, or transfer effect.

    Void is not modeled as an object. It is represented only as the boundary
    condition for content that cannot be carried, cannot express a difference,
    or cannot produce a transfer effect.

    This guard does not block transient expression, exploratory wording, or
    self-talk. It only decides whether a candidate may stabilize as an object,
    write into memory, or become a committed structure.
    """

    def inspect(self, candidate: object) -> VoidBoundaryCheck:
        """Return the three-part void boundary readout.

        A candidate is allowed to stabilize only when it has a carrier, an
        explicit difference-bearing signature, and a reproducible transfer
        effect through relation, source, or trace. Positive q alone is not
        enough to turn void content into a stable object.
        """

        carrier_key = getattr(candidate, "carrier_key", "")
        signature = getattr(candidate, "signature", ())
        relations = getattr(candidate, "relations", ())
        source_ref = getattr(candidate, "source_ref", "")
        trace_refs = getattr(candidate, "trace_refs", ())

        has_carrier = bool(carrier_key)
        has_difference = bool(signature)
        has_transfer_effect = bool(relations or source_ref or trace_refs)
        return VoidBoundaryCheck(
            has_carrier=has_carrier,
            has_difference=has_difference,
            has_transfer_effect=has_transfer_effect,
            passed=has_carrier and has_difference and has_transfer_effect,
        )

    def check(self, candidate: object) -> bool:
        """Return whether a candidate may stabilize past the void boundary."""

        return self.inspect(candidate).passed


class ConservationGuard:
    """Check existence-budget conservation."""

    def check(
        self,
        values: Dict[str, float],
        total_q: float = 1.0,
        epsilon: float = 1e-9,
    ) -> bool:
        return abs(sum(values.values()) - total_q) <= epsilon


__all__ = [
    "ConservationGuard",
    "VoidBoundaryCheck",
    "VoidGuard",
]
