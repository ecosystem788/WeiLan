"""WeiLan kernel: carrier schema.

A carrier is the minimal unit that can hold existence, participate in
relations, and enter dynamics. Concepts without a carrier should be blocked
by the void boundary rather than preserved as stable objects.
"""

from dataclasses import dataclass
from typing import Tuple, Any


@dataclass
class Carrier:
    """Minimal dynamics carrier."""

    carrier_key: str
    carrier_type: str
    q: float = 0.0
    signature: Tuple[Any, ...] = ()
    source_ref: str = ""
    relations: Tuple[str, ...] = ()
    active: bool = True
