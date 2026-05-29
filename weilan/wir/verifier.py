"""WIR: minimal verifier."""

from typing import Any, Dict


class WirVerifier:
    """Minimal WIR state and dump verifier."""

    def verify_minimal_state(self, state: object) -> Dict[str, Any]:
        objects = getattr(state, "objects", {})
        relations = getattr(state, "relations", {})
        events = getattr(state, "events", {})
        operators = getattr(state, "operators", {})
        guards = getattr(state, "guards", {})
        return {
            "wir_state_ready": state is not None,
            "object_registry_ready": isinstance(objects, dict),
            "relation_registry_ready": isinstance(relations, dict),
            "event_registry_ready": isinstance(events, dict),
            "operator_registry_ready": isinstance(operators, dict),
            "guard_registry_ready": isinstance(guards, dict),
            "object_count": len(objects) if isinstance(objects, dict) else 0,
            "relation_count": len(relations) if isinstance(relations, dict) else 0,
            "event_count": len(events) if isinstance(events, dict) else 0,
            "operator_count": len(operators) if isinstance(operators, dict) else 0,
            "guard_count": len(guards) if isinstance(guards, dict) else 0,
        }

    def verify_minimal_dump(self, dump: object) -> Dict[str, Any]:
        objects = getattr(dump, "objects", None)
        relations = getattr(dump, "relations", None)
        events = getattr(dump, "events", None)
        operators = getattr(dump, "operators", None)
        guards = getattr(dump, "guards", None)
        return {
            "wir_dump_ready": dump is not None,
            "dump_object_list_ready": isinstance(objects, list),
            "dump_relation_list_ready": isinstance(relations, list),
            "dump_event_list_ready": isinstance(events, list),
            "dump_operator_list_ready": isinstance(operators, list),
            "dump_guard_list_ready": isinstance(guards, list),
            "dump_object_count": len(objects) if isinstance(objects, list) else 0,
            "dump_relation_count": len(relations) if isinstance(relations, list) else 0,
            "dump_event_count": len(events) if isinstance(events, list) else 0,
            "dump_operator_count": len(operators) if isinstance(operators, list) else 0,
            "dump_guard_count": len(guards) if isinstance(guards, list) else 0,
        }
