"""WIR: operator schema."""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class WirOperator:
    """WIR structural transition rule.

    Operators describe what kind of state transition may occur. They are not
    raw Python function names.
    """

    operator_id: str
    operator_type: str
    input_object_types: Tuple[str, ...] = ()
    output_object_types: Tuple[str, ...] = ()
    guard_refs: Tuple[str, ...] = ()
    effect_type: str = ""
