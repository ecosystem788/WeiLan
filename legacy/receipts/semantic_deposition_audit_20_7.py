"""Receipt for SEMANTIC-DEPOSITION-AUDIT-20.7."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.receipts.small_semantic_corpus_validation_20_6 import (
    generate_small_semantic_corpus_validation_20_6_receipt,
)
from weilan.semantic_deposition.deposition_audit import (
    SOURCE_VERSION,
    VERSION,
    build_semantic_deposition_audit_report,
)


@dataclass(frozen=True)
class SemanticDepositionAudit20_7Receipt:
    version: str
    source_version: str
    source_small_semantic_corpus_validation_20_6_ready: bool

    semantic_deposition_audit_20_7_ready: bool
    deposition_audit_item_count: int
    external_signal_audit_item_count: int
    negative_path_audit_item_count: int
    all_depositions_have_kernel_trace: bool
    source_trace_continuity_verified: bool
    external_embeddings_used_as_signals_only: bool
    semantic_pressure_generated_by_weilan_rules: bool
    overmerge_prevention_verified: bool
    deposition_origin_is_trajectory_derived_role_structure: bool
    recall_signature_lineage_traces_to_occurrence_carrier: bool
    external_library_bypasses_kernel: bool
    negative_paths_verified: bool
    only_embedding_similarity_without_dynamic_edge_fails: bool
    missing_role_competition_outcome_fails: bool
    insufficient_winner_margin_fails: bool
    wrong_role_candidate_missing_fails: bool
    external_similarity_direct_binding_fails: bool
    stable_semantic_memory_created: bool
    semantic_attractor_created: bool
    decision_merge_started: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    output_created: bool
    receipt_ready: bool


def generate_semantic_deposition_audit_20_7_receipt() -> Dict[str, object]:
    source_receipt = generate_small_semantic_corpus_validation_20_6_receipt()
    report = build_semantic_deposition_audit_report()

    source_ready = bool(source_receipt["small_semantic_corpus_validation_20_6_ready"])
    runtime_decision_finalized = False
    runtime_execution_started = False
    output_created = False
    ready = all((
        source_ready,
        report.semantic_deposition_audit_20_7_ready,
        report.all_depositions_have_kernel_trace,
        report.source_trace_continuity_verified,
        report.external_embeddings_used_as_signals_only,
        report.semantic_pressure_generated_by_weilan_rules,
        report.overmerge_prevention_verified,
        report.deposition_origin_is_trajectory_derived_role_structure,
        report.recall_signature_lineage_traces_to_occurrence_carrier,
        not report.external_library_bypasses_kernel,
        report.negative_paths_verified,
        report.only_embedding_similarity_without_dynamic_edge_fails,
        report.missing_role_competition_outcome_fails,
        report.insufficient_winner_margin_fails,
        report.wrong_role_candidate_missing_fails,
        report.external_similarity_direct_binding_fails,
        not report.stable_semantic_memory_created,
        not report.semantic_attractor_created,
        not report.decision_merge_started,
        not runtime_decision_finalized,
        not runtime_execution_started,
        not output_created,
    ))

    return asdict(SemanticDepositionAudit20_7Receipt(
        version=VERSION,
        source_version=SOURCE_VERSION,
        source_small_semantic_corpus_validation_20_6_ready=source_ready,
        semantic_deposition_audit_20_7_ready=ready,
        deposition_audit_item_count=len(report.deposition_items),
        external_signal_audit_item_count=len(report.external_signal_items),
        negative_path_audit_item_count=len(report.negative_path_items),
        all_depositions_have_kernel_trace=report.all_depositions_have_kernel_trace,
        source_trace_continuity_verified=report.source_trace_continuity_verified,
        external_embeddings_used_as_signals_only=report.external_embeddings_used_as_signals_only,
        semantic_pressure_generated_by_weilan_rules=report.semantic_pressure_generated_by_weilan_rules,
        overmerge_prevention_verified=report.overmerge_prevention_verified,
        deposition_origin_is_trajectory_derived_role_structure=report.deposition_origin_is_trajectory_derived_role_structure,
        recall_signature_lineage_traces_to_occurrence_carrier=report.recall_signature_lineage_traces_to_occurrence_carrier,
        external_library_bypasses_kernel=report.external_library_bypasses_kernel,
        negative_paths_verified=report.negative_paths_verified,
        only_embedding_similarity_without_dynamic_edge_fails=report.only_embedding_similarity_without_dynamic_edge_fails,
        missing_role_competition_outcome_fails=report.missing_role_competition_outcome_fails,
        insufficient_winner_margin_fails=report.insufficient_winner_margin_fails,
        wrong_role_candidate_missing_fails=report.wrong_role_candidate_missing_fails,
        external_similarity_direct_binding_fails=report.external_similarity_direct_binding_fails,
        stable_semantic_memory_created=report.stable_semantic_memory_created,
        semantic_attractor_created=report.semantic_attractor_created,
        decision_merge_started=report.decision_merge_started,
        runtime_decision_finalized=runtime_decision_finalized,
        runtime_execution_started=runtime_execution_started,
        output_created=output_created,
        receipt_ready=ready,
    ))


def main() -> None:
    receipt = generate_semantic_deposition_audit_20_7_receipt()
    print("=" * 80)
    print("SEMANTIC DEPOSITION AUDIT 20.7 RECEIPT")
    print("=" * 80)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 80)
    if not receipt["receipt_ready"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
