"""WIR: event schema."""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class WirEvent:
    """WIR event emitted by an operator."""

    event_id: str
    event_type: str
    source_operator: str = ""
    input_refs: Tuple[str, ...] = ()
    output_refs: Tuple[str, ...] = ()
    step_index: int = 0
