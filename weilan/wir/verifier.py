"""WIR: minimal verifier."""

from typing import Dict, Any


class WirVerifier:
    """Minimal WIR state verifier for ARCH-RESET-1.1."""

    def verify_minimal_state(self, state: object) -> Dict[str, Any]:
        objects = getattr(state, "objects", {})
        operators = getattr(state, "operators", {})
        guards = getattr(state, "guards", {})
        return {
            "wir_state_ready": state is not None,
            "object_registry_ready": isinstance(objects, dict),
            "operator_registry_ready": isinstance(operators, dict),
            "guard_registry_ready": isinstance(guards, dict),
            "object_count": len(objects) if isinstance(objects, dict) else 0,
            "operator_count": len(operators) if isinstance(operators, dict) else 0,
            "guard_count": len(guards) if isinstance(guards, dict) else 0,
        }
