"""WIR: structural verifier."""

from dataclasses import asdict, is_dataclass
from typing import Any, Dict, Iterable, Set, Tuple


def _as_mapping(item: Any) -> Dict[str, Any]:
    if is_dataclass(item):
        return asdict(item)
    if isinstance(item, dict):
        return dict(item)
    return {
        name: getattr(item, name)
        for name in dir(item)
        if not name.startswith("_") and not callable(getattr(item, name))
    }


def _item_id(item: Any, id_fields: Tuple[str, ...]) -> str:
    mapping = _as_mapping(item)
    for field_name in id_fields:
        value = mapping.get(field_name, "")
        if value:
            return str(value)
    return ""


def _registry_ids(registry: Any, id_fields: Tuple[str, ...]) -> Set[str]:
    if isinstance(registry, dict):
        ids = set(str(key) for key in registry.keys())
        ids.update(
            _item_id(item, id_fields)
            for item in registry.values()
            if _item_id(item, id_fields)
        )
        return ids
    if isinstance(registry, list):
        return {
            _item_id(item, id_fields)
            for item in registry
            if _item_id(item, id_fields)
        }
    return set()


def _registry_key_id_aligned(registry: Any, id_fields: Tuple[str, ...]) -> bool:
    if not isinstance(registry, dict):
        return False
    for key, item in registry.items():
        item_id = _item_id(item, id_fields)
        if item_id and str(key) != item_id:
            return False
    return True


def _iter_items(registry: Any) -> Iterable[Any]:
    if isinstance(registry, dict):
        return registry.values()
    if isinstance(registry, list):
        return registry
    return ()


class WirVerifier:
    """Verify WIR registry shape, reference closure and guard status."""

    def verify_minimal_state(self, state: object) -> Dict[str, Any]:
        objects = getattr(state, "objects", {})
        relations = getattr(state, "relations", {})
        events = getattr(state, "events", {})
        operators = getattr(state, "operators", {})
        guards = getattr(state, "guards", {})
        object_ids = _registry_ids(objects, ("object_id",))
        relation_ids = _registry_ids(relations, ("relation_id",))
        event_ids = _registry_ids(events, ("event_id",))
        operator_ids = _registry_ids(operators, ("operator_id",))
        guard_ids = _registry_ids(guards, ("guard_id",))
        object_ref_errors = []
        event_ref_errors = []
        operator_ref_errors = []

        state_ref_ids = object_ids | relation_ids | event_ids
        for relation in _iter_items(relations):
            mapping = _as_mapping(relation)
            relation_id = str(mapping.get("relation_id", ""))
            source_id = str(mapping.get("source_object_id", ""))
            target_id = str(mapping.get("target_object_id", ""))
            if source_id and source_id not in state_ref_ids:
                object_ref_errors.append((relation_id, "source_object_id", source_id))
            if target_id and target_id not in state_ref_ids:
                object_ref_errors.append((relation_id, "target_object_id", target_id))

        for event in _iter_items(events):
            mapping = _as_mapping(event)
            event_id = str(mapping.get("event_id", ""))
            source_operator = str(mapping.get("source_operator", ""))
            if source_operator and source_operator not in operator_ids:
                operator_ref_errors.append((event_id, "source_operator", source_operator))
            for ref in tuple(mapping.get("input_refs", ()) or ()) + tuple(mapping.get("output_refs", ()) or ()):
                ref_id = str(ref)
                if ref_id and ref_id not in state_ref_ids:
                    event_ref_errors.append((event_id, "state_ref", ref_id))

        guard_ref_errors = []
        for operator in _iter_items(operators):
            mapping = _as_mapping(operator)
            operator_id = str(mapping.get("operator_id", ""))
            for guard_ref in tuple(mapping.get("guard_refs", ()) or ()):
                guard_id = str(guard_ref)
                if guard_id and guard_id not in guard_ids:
                    guard_ref_errors.append((operator_id, "guard_ref", guard_id))

        guard_contracts_passed = all(
            bool(_as_mapping(guard).get("passed", False))
            for guard in _iter_items(guards)
        ) if isinstance(guards, (dict, list)) else False
        registry_key_id_aligned = all((
            _registry_key_id_aligned(objects, ("object_id",)),
            _registry_key_id_aligned(relations, ("relation_id",)),
            _registry_key_id_aligned(events, ("event_id",)),
            _registry_key_id_aligned(operators, ("operator_id",)),
            _registry_key_id_aligned(guards, ("guard_id",)),
        ))
        reference_closure_valid = not (
            object_ref_errors
            or event_ref_errors
            or operator_ref_errors
            or guard_ref_errors
        )

        result = {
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
            "registry_key_id_aligned": registry_key_id_aligned,
            "relation_object_refs_closed": not object_ref_errors,
            "event_state_refs_closed": not event_ref_errors,
            "event_operator_refs_closed": not operator_ref_errors,
            "operator_guard_refs_closed": not guard_ref_errors,
            "guard_contracts_passed": guard_contracts_passed,
            "dangling_relation_ref_count": len(object_ref_errors),
            "dangling_event_ref_count": len(event_ref_errors),
            "dangling_operator_ref_count": len(operator_ref_errors),
            "dangling_guard_ref_count": len(guard_ref_errors),
            "reference_closure_valid": reference_closure_valid,
            "wir_state_structurally_valid": all((
                state is not None,
                isinstance(objects, dict),
                isinstance(relations, dict),
                isinstance(events, dict),
                isinstance(operators, dict),
                isinstance(guards, dict),
                registry_key_id_aligned,
                reference_closure_valid,
                guard_contracts_passed,
            )),
            "reference_errors": {
                "relation_object_refs": object_ref_errors,
                "event_state_refs": event_ref_errors,
                "event_operator_refs": operator_ref_errors,
                "operator_guard_refs": guard_ref_errors,
            },
        }
        return result

    def verify_minimal_dump(self, dump: object) -> Dict[str, Any]:
        objects = getattr(dump, "objects", None)
        relations = getattr(dump, "relations", None)
        events = getattr(dump, "events", None)
        operators = getattr(dump, "operators", None)
        guards = getattr(dump, "guards", None)
        pseudo_state = type(
            "WirDumpPseudoState",
            (),
            {
                "objects": objects,
                "relations": relations,
                "events": events,
                "operators": operators,
                "guards": guards,
            },
        )()
        structural = self.verify_minimal_state(pseudo_state)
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
            "dump_reference_closure_valid": structural["reference_closure_valid"],
            "dump_guard_contracts_passed": structural["guard_contracts_passed"],
            "wir_dump_structurally_valid": all((
                dump is not None,
                isinstance(objects, list),
                isinstance(relations, list),
                isinstance(events, list),
                isinstance(operators, list),
                isinstance(guards, list),
                structural["reference_closure_valid"],
                structural["guard_contracts_passed"],
            )),
            "reference_errors": structural["reference_errors"],
        }
