"""WIR: state schema."""

from dataclasses import dataclass, field
from typing import Dict, Any


@dataclass
class WirState:
    """Container for WIR objects, relations, events, operators and guards."""

    objects: Dict[str, Any] = field(default_factory=dict)
    relations: Dict[str, Any] = field(default_factory=dict)
    events: Dict[str, Any] = field(default_factory=dict)
    operators: Dict[str, Any] = field(default_factory=dict)
    guards: Dict[str, Any] = field(default_factory=dict)
