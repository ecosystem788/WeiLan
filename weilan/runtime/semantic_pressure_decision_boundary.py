"""Decision merge boundary contract for 20.0.

20.0 turns the 19.7 future decision-merge boundary into an explicit contract.
It does not create baseline decision candidates, pressure merge candidates, final
decisions, execution, output, competition, collapse, regroup, or stable semantics.
"""

from dataclasses import dataclass

from weilan.runtime.semantic_pressure_influence import (
    SEMANTIC_PRESSURE