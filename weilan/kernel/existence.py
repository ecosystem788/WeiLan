"""WeiLan kernel: conserved existence budget.

This module defines the minimal conservation boundary used by later
carrier, WIR, memory and semantic dynamics layers.
"""

from dataclasses import dataclass
from typing import Dict


@dataclass
class ExistenceBudget:
    """Conserved amount of distributable existence.

    In WeiLan, difference, activity and pressure may change, but the
    distributable existence budget must be redistributed rather than drift.
    """

    total_q: float = 1.0
    epsilon: float = 1e-9

    def normalize(self, values: Dict[str, float]) -> Dict[str, float]:
        """Return a normalized copy whose values sum to total_q.

        Empty or non-positive input returns an empty distribution, leaving the
        caller to decide whether VoidGuard should block the candidate field.
        """

        positive_values = {key: max(float(value), 0.0) for key, value in values.items()}
        current_total = sum(positive_values.values())
        if current_total <= self.epsilon:
            return {}
        scale = self.total_q / current_total
        return {key: value * scale for key, value in positive_values.items()}

    def check_conserved(self, values: Dict[str, float]) -> bool:
        """Check whether a distribution is conserved within epsilon."""

        return abs(sum(values.values()) - self.total_q) <= self.epsilon
