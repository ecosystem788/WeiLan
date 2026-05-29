"""WeiLan kernel: guard schemas."""

from typing import Dict, Any


class VoidGuard:
    """Block candidates without carrier, difference, or transfer trace."""

    def check(self, candidate: object) -> bool:
        """A minimal candidate must expose a carrier key or a signature."""

        carrier_key = getattr(candidate, "carrier_key", "")
        signature = getattr(candidate, "signature", ())
        return bool(carrier_key or signature)


class ConservationGuard:
    """Check existence-budget conservation."""

    def check(
        self,
        values: Dict[str, float],
        total_q: float = 1.0,
        epsilon: float = 1e-9,
    ) -> bool:
        return abs(sum(values.values()) - total_q) <= epsilon
