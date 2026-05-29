"""WIR: guard schema."""

from dataclasses import dataclass


@dataclass
class WirGuard:
    """WIR guard contract."""

    guard_id: str
    guard_type: str
    expected: str = ""
    passed: bool = False
