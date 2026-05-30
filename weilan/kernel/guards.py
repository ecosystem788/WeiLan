"""WeiLan kernel: guard schemas."""

from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class VoidBoundaryCheck:
    """Three-part boundary for blocking non-carried void content."""

    has_carrier: bool
    has_difference: bool
    has_transfer_effect: bool
    passed: bool


class VoidGuard:
    """Block candidates without carrier, difference, or transfer effect."""

    def inspect(self, candidate: object) -> VoidBoundaryCheck:
        """Return the three-part void boundary readout.

        A candidate is allowed to stabilize only when it has a carrier, some
        difference-bearing signature, and a possible transfer effect.
        """

        carrier_key = getattr(candidate, "carrier_key", "")
        signature = getattr(candidate, "signature", ())
        q_value = float(getattr(candidate, "q", 0.0) or 0.0)
        relations = getattr(candidate, "relations", ())
        source_ref = getattr(candidate, "source_ref", "")
        trace_refs = getattr(candidate, "trace_refs", ())

        has_carrier = bool(carrier_key)
        has_difference = bool(signature) or q_value > 0.0
        has_transfer_effect = bool(relations or source_ref or trace_refs or q_value > 0.0)
        return VoidBoundaryCheck(
            has_carrier=has_carrier,
            has_difference=has_difference,
            has_transfer_effect=has_transfer_effect,
            passed=has_carrier and has_difference and has_transfer_effect,
        )

    def check(self, candidate: object) -> bool:
        """Return whether a candidate passes the void boundary."""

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
