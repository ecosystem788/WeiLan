"""WIR: dump schema."""

from dataclasses import dataclass, field
from typing import List, Any


@dataclass
class WirDump:
    """Serializable WIR state snapshot."""

    dump_version: str = "ARCH-RESET-1.1"
    objects: List[Any] = field(default_factory=list)
    relations: List[Any] = field(default_factory=list)
    events: List[Any] = field(default_factory=list)
    operators: List[Any] = field(default_factory=list)
    guards: List[Any] = field(default_factory=list)
