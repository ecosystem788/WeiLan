"""WIR: object schema.

WIR is WeiLan's structural intermediate language. A WirObject describes a
stable structural identity, not a Python runtime object and not a natural
language label.
"""

from dataclasses import dataclass
from typing import Tuple, Any


@dataclass
class WirObject:
    """WIR structural object."""

    object_id: str
    object_type: str
    identity: Tuple[Any, ...] = ()
    carrier_key: str = ""
    q: float = 0.0
    source: str = ""
    signature: Tuple[Any, ...] = ()
