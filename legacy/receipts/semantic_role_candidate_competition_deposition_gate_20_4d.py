"""Receipt for SEMANTIC-ROLE-CANDIDATE-COMPETITION-DEPOSITION-GATE-20.4d."""

from dataclasses import asdict, dataclass
from typing import Dict, Tuple

from weilan.language_ingress.occurrence_carrier import build_language_occurrence_carrier
from weilan.receipts.wir_trajectory_projection_dynamic_edge_evidence_20_4c import (
    generate_wir_trajectory_projection_dynamic_edge_evidence_20_4c_receipt,
)
from weilan.semantic_deposition.deposition_gate import (
    build_semantic_role_deposition_gate,
    write_role_outcome_to_derived_extensions,
)
from weilan.semantic_deposition.role_candidate import (
    COARSE_COMPETITION_NOTE,
    SEMANTIC_ROLE_CANDIDATE_COMPETITION_20_4D_SOURCE_VERSION,
    SEMANTIC_ROLE_CANDIDATE_COMPETITION_20_4D_VERSION,
    build_role_candidates_for_sample,
)
from weilan.semantic_deposition.role_competition import (
    SemanticRoleCompetitionResult,
    run_semantic_role_candidate_competition,
)


@dataclass(frozen=True)
class SemanticRoleCandidateCompetitionDepositionGate20_4dReceipt:
    version: str
    source_version: str
    source_wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready: bool

    semantic_role_candidate_competition_deposition_gate_20_4d_ready: bool
    role_candidate_carriers_created: bool
    unknown_or_defer_candidate_always_present: bool
    candidate_count_gte_2_enforced: bool
    winner_margin_top2_used_as_gate: bool
    winner_margin_avg_recorded_as_diagnostic: bool
    proposal_gate_layer_a_implemented: bool
    memory_candidate_gate_layer_b_implemented: bool
    recall_signature_v1_created: bool
    dynamic_edge_type_in_recall_signature: bool
    context_feature_hash_in_recall_signature: bool
    role_outcome_written_to_derived_extensions: bool
    raw_trajectory_layers_not_modified: bool

    red_apple_modifies_winner: bool
    apple_is_red_asserts_property_winner: bool
    dog_bite_human_agent_patient_correct: bool
    human_bite_dog_agent_patient_reversed: bool
    agent_slot_correct_agent_winner: bool
    agent_slot_wrong_agent_candidate_exists_and_loses: bool
    agent_slot_unknown_or_defer_exists_and_loses: bool
    patient_slot_correct_patient_winner: bool
    patient_slot_wrong_patient_candidate_exists_and_loses: bool
    patient_slot_unknown_or_defer_exists_and_loses: bool

    stable_semantic_memory_not_created: bool
    coarse_competition_note_documented: bool
    rules_directly_decide_semantic_edge: bool
    embedding_used: bool
    recurrence_threshold_implemented: bool
    stable_semantic_binding_created: bool
    receipt_ready: bool


def _sample_occurrence(sample_id: str, tokens: Tuple[str, ...]):
    return build_language_occurrence_carrier(
        occurrence_id=f"{sample_id}:occurrence:0",
        surface_form="".join(tokens),
        sentence_ref=f"{sample_id}:sentence",
        left_context=(),
        right_context=tokens,
        span_ref=f"{sample_id}:span",
        provisional_type_ref=f"{sample_id}:provisional_type",
    )


def _run_sample(sample_id: str, tokens: Tuple[str, ...], relation_focus: str = "default") -> Dict[str, object]:
    occurrence = _sample_occurrence(sample_id, tokens)
    dynamic_edge_ref = f"{sample_id}:dynamic_edge:support_on"
    source_lineage_ref = f"{sample_id}:source_lineage"
    candidates = build_role_candidates_for_sample(
        sample_id=sample_id,
        tokens=tokens,
        dynamic_edge_ref=dynamic_edge_ref,
        source_lineage_ref=source_lineage_ref,
        relation_focus=relation_focus,
    )
    competition = run_semantic_role_candidate_competition(
        competition_id=f"{sample_id}:competition",
        candidates=candidates,
    )
    gate = build_semantic_role_deposition_gate(
        deposition_id=f"{sample_id}:deposition",
        competition=competition,
        occurrence=occurrence,
        trajectory_step_count=3,
        q_conservation_verified=competition.q_conservation_verified,
        dynamic_edge_evidence_ref=dynamic_edge_ref,
        wir_ingress_ref=f"{sample_id}:wir_ingress_ref",
        carrier_set_ref=f"{sample_id}:carrier_set_ref",
        source_trace_ref=f"{sample_id}:source_trace_ref",
    )
    occurrence_with_role_outcome = write_role_outcome_to_derived_extensions(
        occurrence=occurrence,
        role_outcome_ref=gate.role_outcome_ref,
    )
    return {
        "occurrence": occurrence,
        "occurrence_with_role_outcome": occurrence_with_role_outcome,
        "candidates": candidates,
        "competition": competition,
        "gate": gate,
    }


def build_semantic_role_candidate_competition_deposition_gate_20_4d_sample() -> Dict[str, object]:
    source_20_4c_receipt = generate_wir_trajectory_projection_dynamic_edge_evidence_20_4c_receipt()
    samples = {
        "red_apple": _run_sample("red_apple", ("红", "苹果")),
        "apple_is_red": _run_sample("apple_is_red", ("苹果", "很", "红")),
        "dog_bite_human_agent": _run_sample("dog_bite_human_agent", ("狗", "咬", "人"), "agent"),
        "dog_bite_human_patient": _run_sample("dog_bite_human_patient", ("狗", "咬", "人"), "patient"),
        "human_bite_dog_agent": _run_sample("human_bite_dog_agent", ("人", "咬", "狗"), "agent"),
        "human_bite_dog_patient": _run_sample("human_bite_dog_patient", ("人", "咬", "狗"), "patient"),
    }
    return {
        "source_20_4c_receipt": source_20_4c_receipt,
        "samples": samples,
    }


def _winner_tuple(sample: Dict[str, object]) -> Tuple[str, str, str]:
    gate = sample["gate"]
    return (gate.winner_role_type, gate.source_term, gate.target_term)


def _all_competitions(samples: Dict[str, Dict[str, object]]) -> Tuple[SemanticRoleCompetitionResult, ...]:
    return tuple(sample["competition"] for sample in samples.values())


def _candidate_loses(sample: Dict[str, object], candidate_key_part: str) -> bool:
    competition = sample["competition"]
    return any(
        candidate_key_part in candidate.candidate_key
        for candidate in sample["candidates"]
    ) and candidate_key_part not in competition.winner_candidate_key


def _role_slot_checks(samples: Dict[str, Dict[str, object]]) -> Dict[str, bool]:
    agent_samples = (
        samples["dog_bite_human_agent"],
        samples["human_bite_dog_agent"],
    )
    patient_samples = (
        samples["dog_bite_human_patient"],
        samples["human_bite_dog_patient"],
    )
    agent_slot_correct_agent_winner = all(
        sample["gate"].winner_role_type == "agent_of"
        and ":candidate:agent:" in sample["competition"].winner_candidate_key
        for sample in agent_samples
    )
    agent_slot_wrong_agent_candidate_exists_and_loses = all(
        _candidate_loses(sample, ":candidate:agent_wrong:")
        for sample in agent_samples
    )
    agent_slot_unknown_or_defer_exists_and_loses = all(
        _candidate_loses(sample, ":candidate:unknown_or_defer")
        for sample in agent_samples
    )
    patient_slot_correct_patient_winner = all(
        sample["gate"].winner_role_type == "patient_of"
        and ":candidate:patient:" in sample["competition"].winner_candidate_key
        for sample in patient_samples
    )
    patient_slot_wrong_patient_candidate_exists_and_loses = all(
        _candidate_loses(sample, ":candidate:patient_wrong:")
        for sample in patient_samples
    )
    patient_slot_unknown_or_defer_exists_and_loses = all(
        _candidate_loses(sample, ":candidate:unknown_or_defer")
        for sample in patient_samples
    )
    role_slot_candidate_counts_valid = all(
        len(sample["candidates"]) >= 3
        and len({candidate.role_slot for candidate in sample["candidates"]}) == 1
        for sample in agent_samples + patient_samples
    )
    return {
        "agent_slot_correct_agent_winner": agent_slot_correct_agent_winner,
        "agent_slot_wrong_agent_candidate_exists_and_loses": agent_slot_wrong_agent_candidate_exists_and_loses,
        "agent_slot_unknown_or_defer_exists_and_loses": agent_slot_unknown_or_defer_exists_and_loses,
        "patient_slot_correct_patient_winner": patient_slot_correct_patient_winner,
        "patient_slot_wrong_patient_candidate_exists_and_loses": patient_slot_wrong_patient_candidate_exists_and_loses,
        "patient_slot_unknown_or_defer_exists_and_loses": patient_slot_unknown_or_defer_exists_and_loses,
        "role_slot_candidate_counts_valid": role_slot_candidate_counts_valid,
    }


def generate_semantic_role_candidate_competition_deposition_gate_20_4d_receipt() -> Dict[str, object]:
    sample = build_semantic_role_candidate_competition_deposition_gate_20_4d_sample()
    source_receipt = sample["source_20_4c_receipt"]
    samples = sample["samples"]
    competitions = _all_competitions(samples)
    gates = tuple(item["gate"] for item in samples.values())
    occurrences_with_role_outcome = tuple(item["occurrence_with_role_outcome"] for item in samples.values())

    source_ready = bool(source_receipt["receipt_ready"])
    role_candidate_carriers_created = all(competition.candidate_count > 0 for competition in competitions)
    unknown_or_defer_candidate_always_present = all(
        competition.unknown_or_defer_candidate_present for competition in competitions
    )
    candidate_count_gte_2_enforced = all(competition.candidate_count_gte_2 for competition in competitions)
    winner_margin_top2_used_as_gate = all(
        gate.proposal_gate.winner_margin_top2_gte_threshold for gate in gates
    )
    winner_margin_avg_recorded_as_diagnostic = all(
        competition.winner_margin_avg != competition.winner_margin_top2 for competition in competitions
    )
    proposal_gate_layer_a_implemented = all(gate.proposal_gate.proposal_gate_passed for gate in gates)
    memory_candidate_gate_layer_b_implemented = all(
        gate.memory_candidate_gate.memory_candidate_gate_passed for gate in gates
    )
    recall_signature_v1_created = all(
        gate.recall_signature.signature_version == "20.4d.v1" for gate in gates
    )
    dynamic_edge_type_in_recall_signature = all(
        bool(gate.recall_signature.dynamic_edge_type) for gate in gates
    )
    context_feature_hash_in_recall_signature = all(
        bool(gate.recall_signature.context_feature_hash) for gate in gates
    )
    role_outcome_written_to_derived_extensions = all(
        gate.role_outcome_ref in occurrence.raw_trajectory_signature.derived_extensions
        for gate, occurrence in zip(gates, occurrences_with_role_outcome)
    )
    raw_trajectory_layers_not_modified = all(
        gate.raw_trajectory_layers_not_modified
        and occurrence.raw_trajectory_signature.raw_layers_immutable
        for gate, occurrence in zip(gates, occurrences_with_role_outcome)
    )

    red_apple_modifies_winner = _winner_tuple(samples["red_apple"]) == ("modifies", "红", "苹果")
    apple_is_red_asserts_property_winner = _winner_tuple(samples["apple_is_red"]) == (
        "asserts_property_of",
        "红",
        "苹果",
    )
    dog_agent = _winner_tuple(samples["dog_bite_human_agent"]) == ("agent_of", "狗", "咬")
    dog_patient = _winner_tuple(samples["dog_bite_human_patient"]) == ("patient_of", "人", "咬")
    human_agent = _winner_tuple(samples["human_bite_dog_agent"]) == ("agent_of", "人", "咬")
    human_patient = _winner_tuple(samples["human_bite_dog_patient"]) == ("patient_of", "狗", "咬")
    dog_bite_human_agent_patient_correct = dog_agent and dog_patient
    human_bite_dog_agent_patient_reversed = human_agent and human_patient
    role_slot_checks = _role_slot_checks(samples)

    stable_semantic_memory_not_created = all(not gate.stable_semantic_memory_created for gate in gates)
    rules_directly_decide_semantic_edge = any(
        competition.rules_directly_decide_semantic_edge for competition in competitions
    )
    embedding_used = any(
        any(candidate.embedding_used for candidate in sample_item["candidates"])
        for sample_item in samples.values()
    )
    recurrence_threshold_implemented = any(gate.recurrence_threshold_implemented for gate in gates)
    stable_semantic_binding_created = any(
        gate.memory_candidate_gate.stable_binding_created for gate in gates
    )
    coarse_competition_note_documented = bool(COARSE_COMPETITION_NOTE)

    ready = all((
        source_ready,
        role_candidate_carriers_created,
        unknown_or_defer_candidate_always_present,
        candidate_count_gte_2_enforced,
        winner_margin_top2_used_as_gate,
        proposal_gate_layer_a_implemented,
        memory_candidate_gate_layer_b_implemented,
        recall_signature_v1_created,
        dynamic_edge_type_in_recall_signature,
        context_feature_hash_in_recall_signature,
        role_outcome_written_to_derived_extensions,
        raw_trajectory_layers_not_modified,
        red_apple_modifies_winner,
        apple_is_red_asserts_property_winner,
        dog_bite_human_agent_patient_correct,
        human_bite_dog_agent_patient_reversed,
        role_slot_checks["agent_slot_correct_agent_winner"],
        role_slot_checks["agent_slot_wrong_agent_candidate_exists_and_loses"],
        role_slot_checks["agent_slot_unknown_or_defer_exists_and_loses"],
        role_slot_checks["patient_slot_correct_patient_winner"],
        role_slot_checks["patient_slot_wrong_patient_candidate_exists_and_loses"],
        role_slot_checks["patient_slot_unknown_or_defer_exists_and_loses"],
        role_slot_checks["role_slot_candidate_counts_valid"],
        stable_semantic_memory_not_created,
        coarse_competition_note_documented,
        not rules_directly_decide_semantic_edge,
        not embedding_used,
        not recurrence_threshold_implemented,
        not stable_semantic_binding_created,
    ))
    return asdict(SemanticRoleCandidateCompetitionDepositionGate20_4dReceipt(
        version=SEMANTIC_ROLE_CANDIDATE_COMPETITION_20_4D_VERSION,
        source_version=SEMANTIC_ROLE_CANDIDATE_COMPETITION_20_4D_SOURCE_VERSION,
        source_wir_trajectory_projection_dynamic_edge_evidence_20_4c_ready=source_ready,
        semantic_role_candidate_competition_deposition_gate_20_4d_ready=ready,
        role_candidate_carriers_created=role_candidate_carriers_created,
        unknown_or_defer_candidate_always_present=unknown_or_defer_candidate_always_present,
        candidate_count_gte_2_enforced=candidate_count_gte_2_enforced,
        winner_margin_top2_used_as_gate=winner_margin_top2_used_as_gate,
        winner_margin_avg_recorded_as_diagnostic=winner_margin_avg_recorded_as_diagnostic,
        proposal_gate_layer_a_implemented=proposal_gate_layer_a_implemented,
        memory_candidate_gate_layer_b_implemented=memory_candidate_gate_layer_b_implemented,
        recall_signature_v1_created=recall_signature_v1_created,
        dynamic_edge_type_in_recall_signature=dynamic_edge_type_in_recall_signature,
        context_feature_hash_in_recall_signature=context_feature_hash_in_recall_signature,
        role_outcome_written_to_derived_extensions=role_outcome_written_to_derived_extensions,
        raw_trajectory_layers_not_modified=raw_trajectory_layers_not_modified,
        red_apple_modifies_winner=red_apple_modifies_winner,
        apple_is_red_asserts_property_winner=apple_is_red_asserts_property_winner,
        dog_bite_human_agent_patient_correct=dog_bite_human_agent_patient_correct,
        human_bite_dog_agent_patient_reversed=human_bite_dog_agent_patient_reversed,
        agent_slot_correct_agent_winner=role_slot_checks["agent_slot_correct_agent_winner"],
        agent_slot_wrong_agent_candidate_exists_and_loses=role_slot_checks["agent_slot_wrong_agent_candidate_exists_and_loses"],
        agent_slot_unknown_or_defer_exists_and_loses=role_slot_checks["agent_slot_unknown_or_defer_exists_and_loses"],
        patient_slot_correct_patient_winner=role_slot_checks["patient_slot_correct_patient_winner"],
        patient_slot_wrong_patient_candidate_exists_and_loses=role_slot_checks["patient_slot_wrong_patient_candidate_exists_and_loses"],
        patient_slot_unknown_or_defer_exists_and_loses=role_slot_checks["patient_slot_unknown_or_defer_exists_and_loses"],
        stable_semantic_memory_not_created=stable_semantic_memory_not_created,
        coarse_competition_note_documented=coarse_competition_note_documented,
        rules_directly_decide_semantic_edge=rules_directly_decide_semantic_edge,
        embedding_used=embedding_used,
        recurrence_threshold_implemented=recurrence_threshold_implemented,
        stable_semantic_binding_created=stable_semantic_binding_created,
        receipt_ready=ready,
    ))


def main() -> None:
    receipt = generate_semantic_role_candidate_competition_deposition_gate_20_4d_receipt()
    print("=" * 80)
    print("SEMANTIC ROLE CANDIDATE COMPETITION DEPOSITION GATE 20.4d RECEIPT")
    print("=" * 80)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 80)
    if not receipt["receipt_ready"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
