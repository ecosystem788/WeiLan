"""Receipt for PERCEPT-FRAME-LANGUAGE-INPUT-GROUNDING-10.1."""

from dataclasses import asdict, dataclass
from typing import Dict

from weilan.percept_frame.frame import (
    PERCEPT_FRAME_LANGUAGE_INPUT_10_1_SOURCE_VERSION,
    PERCEPT_FRAME_LANGUAGE_INPUT_10_1_VERSION,
    build_grounded_language_input_slice,
    build_language_input_grounding,
    build_language_input_grounding_guard,
    build_language_input_grounding_view,
)
from weilan.receipts.percept_frame_10_0 import (
    build_percept_frame_10_0_sample,
    generate_percept_frame_10_0_receipt,
)


@dataclass(frozen=True)
class PerceptFrameLanguageInput101Receipt:
    current_version: str
    source_version: str
    source_percept_frame_10_0_ready: bool
    source_percept_frame_created: bool
    source_frame_id: str
    language_input_slice_readable: bool
    language_input_grounding_created: bool
    language_input_grounded_slice_ready: bool
    language_input_grounded_as_current_frame_difference: bool
    language_input_payload_ref_only: bool
    language_input_treated_as_external_command: bool
    language_input_treated_as_output_request: bool
    language_input_treated_as_runtime_instruction: bool
    language_input_forces_next_frame: bool
    current_frame_participation_preserved: bool
    next_frame_candidate_created: bool
    output_readout_started: bool
    feedback_controller_started: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_intent_created: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    percept_frame_language_input_slice_10_1_ready: bool
    close_mode: str


def build_percept_frame_language_input_10_1_sample() -> Dict[str, object]:
    """Build the real 10.1 language input grounding object bundle."""

    source_10_0 = generate_percept_frame_10_0_receipt()
    sample = build_percept_frame_10_0_sample()
    frame = sample["percept_frame"]

    grounding = build_language_input_grounding(
        frame=frame,
    )
    grounding_guard = build_language_input_grounding_guard(
        frame=frame,
        grounding=grounding,
        source_percept_frame_10_0_ready=bool(source_10_0["percept_frame_10_0_ready"]),
    )
    grounded_slice = build_grounded_language_input_slice(
        grounding=grounding,
        guard=grounding_guard,
    )
    grounding_view = build_language_input_grounding_view(
        frame=frame,
        guard=grounding_guard,
        grounded_slice=grounded_slice,
    )

    sample.update({
        "source_percept_frame_10_0_receipt": source_10_0,
        "language_input_grounding": grounding,
        "language_input_grounding_guard": grounding_guard,
        "grounded_language_input_slice": grounded_slice,
        "language_input_grounding_view": grounding_view,
    })
    return sample


def generate_percept_frame_language_input_10_1_receipt() -> Dict[str, object]:
    """Generate the PERCEPT-FRAME-LANGUAGE-INPUT-GROUNDING-10.1 receipt."""

    sample = build_percept_frame_language_input_10_1_sample()

    source_10_0 = sample["source_percept_frame_10_0_receipt"]
    frame = sample["percept_frame"]
    grounding = sample["language_input_grounding"]
    grounding_guard = sample["language_input_grounding_guard"]
    grounded_slice = sample["grounded_language_input_slice"]
    grounding_view = sample["language_input_grounding_view"]

    source_percept_frame_10_0_ready = bool(source_10_0["percept_frame_10_0_ready"])
    source_percept_frame_created = bool(source_10_0["percept_frame_created"])
    language_input_grounding_created = bool(grounding.grounding_ready)

    ready = all((
        source_percept_frame_10_0_ready,
        source_percept_frame_created,
        grounding_guard.guard_passed,
        grounding_view.language_input_grounding_view_ready,
        grounding_view.language_input_slice_readable,
        language_input_grounding_created,
        grounding_view.language_input_grounded_slice_ready,
        grounding_view.language_input_grounded_as_current_frame_difference,
        grounding_view.language_input_payload_ref_only,
        grounding_view.current_frame_participation_preserved,
        not grounding_view.language_input_treated_as_external_command,
        not grounding_view.language_input_treated_as_output_request,
        not grounding_view.language_input_treated_as_runtime_instruction,
        not grounding_view.language_input_forces_next_frame,
        not grounding_view.next_frame_candidate_created,
        not grounding_view.output_readout_started,
        not grounding_view.feedback_controller_started,
        not grounding_view.runtime_decision_finalized,
        not grounding_view.runtime_execution_started,
        not frame.memory_write_performed,
        not grounding_view.output_intent_created,
        not grounding_view.output_created,
        not frame.corpus_loaded,
        not frame.vector_connected,
        not frame.frontend_started,
    ))

    return asdict(PerceptFrameLanguageInput101Receipt(
        current_version=PERCEPT_FRAME_LANGUAGE_INPUT_10_1_VERSION,
        source_version=PERCEPT_FRAME_LANGUAGE_INPUT_10_1_SOURCE_VERSION,
        source_percept_frame_10_0_ready=source_percept_frame_10_0_ready,
        source_percept_frame_created=source_percept_frame_created,
        source_frame_id=frame.frame_id,
        language_input_slice_readable=grounding_view.language_input_slice_readable,
        language_input_grounding_created=language_input_grounding_created,
        language_input_grounded_slice_ready=grounding_view.language_input_grounded_slice_ready,
        language_input_grounded_as_current_frame_difference=grounding_view.language_input_grounded_as_current_frame_difference,
        language_input_payload_ref_only=grounding_view.language_input_payload_ref_only,
        language_input_treated_as_external_command=grounding_view.language_input_treated_as_external_command,
        language_input_treated_as_output_request=grounding_view.language_input_treated_as_output_request,
        language_input_treated_as_runtime_instruction=grounding_view.language_input_treated_as_runtime_instruction,
        language_input_forces_next_frame=grounding_view.language_input_forces_next_frame,
        current_frame_participation_preserved=grounding_view.current_frame_participation_preserved,
        next_frame_candidate_created=grounding_view.next_frame_candidate_created,
        output_readout_started=grounding_view.output_readout_started,
        feedback_controller_started=grounding_view.feedback_controller_started,
        runtime_decision_finalized=grounding_view.runtime_decision_finalized,
        runtime_execution_started=grounding_view.runtime_execution_started,
        memory_write_performed=frame.memory_write_performed,
        output_intent_created=grounding_view.output_intent_created,
        output_created=grounding_view.output_created,
        corpus_loaded=frame.corpus_loaded,
        vector_connected=frame.vector_connected,
        frontend_started=frame.frontend_started,
        percept_frame_language_input_slice_10_1_ready=ready,
        close_mode="language_input_grounded_as_current_frame_difference_only",
    ))


def main() -> None:
    receipt = generate_percept_frame_language_input_10_1_receipt()
    print("=" * 60)
    print("=== PERCEPT FRAME LANGUAGE INPUT 10.1 RECEIPT ===")
    print("=" * 60)
    for key, value in receipt.items():
        print(f"{key}: {value}")
    print("=" * 60)
    if receipt["percept_frame_language_input_slice_10_1_ready"]:
        print("PERCEPT-FRAME-LANGUAGE-INPUT-GROUNDING-10.1 PASSED")
    else:
        print("PERCEPT-FRAME-LANGUAGE-INPUT-GROUNDING-10.1 FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
