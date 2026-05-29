"""WIR: dump schema and stable state dump builder."""

from dataclasses import asdict, dataclass, field, is_dataclass
from typing import Any, Dict, List


@dataclass
class WirDump:
    """Serializable WIR state snapshot."""

    dump_version: str = "WIR-KERNEL-1.2"
    objects: List[Dict[str, Any]] = field(default_factory=list)
    relations: List[Dict[str, Any]] = field(default_factory=list)
    events: List[Dict[str, Any]] = field(default_factory=list)
    operators: List[Dict[str, Any]] = field(default_factory=list)
    guards: List[Dict[str, Any]] = field(default_factory=list)


def _to_serializable_item(item: Any) -> Dict[str, Any]:
    """Convert a WIR dataclass item into a stable dictionary."""

    if is_dataclass(item):
        return asdict(item)
    if isinstance(item, dict):
        return dict(item)
    return {"value": item}


def _sorted_registry_items(registry: Any) -> List[Dict[str, Any]]:
    """Dump registry values in key order for stable diff and handoff."""

    if not isinstance(registry, dict):
        return []
    return [
        _to_serializable_item(registry[key])
        for key in sorted(registry.keys())
    ]


def wir_state_to_dump(
    state: object,
    dump_version: str = "WIR-KERNEL-1.2",
) -> WirDump:
    """Convert a WIR state into a stable serializable dump."""

    return WirDump(
        dump_version=dump_version,
        objects=_sorted_registry_items(getattr(state, "objects", {})),
        relations=_sorted_registry_items(getattr(state, "relations", {})),
        events=_sorted_registry_items(getattr(state, "events", {})),
        operators=_sorted_registry_items(getattr(state, "operators", {})),
        guards=_sorted_registry_items(getattr(state, "guards", {})),
    )


__all__ = ["WirDump", "wir_state_to_dump"]
