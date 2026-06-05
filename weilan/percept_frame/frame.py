"""WeiLan language-first percept frame layer.

PERCEPT-FRAME-10.0 creates the minimum frame object that can carry language,
memory activation, semantic state, runtime state, and output residue as
payload-ref-only slices. It does not start output readout, feedback control,
runtime execution, memory writes, or external scale machinery.
"""

from dataclasses import dataclass, field
from typing import Tuple

PERCEPT_FRAME_10_0_VERSION = "PERCEPT-FRAME-10.0"
PERCEPT_FRAME_10_0_SOURCE_VERSION = "RUNTIME-MEMORY-9.close"
PERCEPT_FRAME_LANGUAGE_INPUT_10_1_VERSION = "PERCEPT-FRAME-LANGUAGE-INPUT-GROUNDING-10.1"
PERCEPT_FRAME_LANGUAGE_INPUT_10_1_SOURCE_VERSION = PERCEPT_FRAME_10_0_VERSION
PERCEPT_FRAME_MEMORY_ACTIVATION_10_2_VERSION = "PERCEPT-FRAME-MEMORY-ACTIVATION-GROUNDING-10.2"
PERCEPT_FRAME_MEMORY_ACTIVATION_10_2_SOURCE_VERSION = PERCEPT_FRAME_LANGUAGE_INPUT_10_1_VERSION
PERCEPT_FRAME_SEMANTIC_STATE_10_3_VERSION = "PERCEPT-FRAME-SEMANTIC-STATE-GROUNDING-10.3"
PERCEPT_FRAME_SEMANTIC_STATE_10_3_SOURCE_VERSION = PERCEPT_FRAME_MEMORY_ACTIVATION_10_2_VERSION
PERCEPT_FRAME_RUNTIME_STATE_10_4_VERSION = "PERCEPT-FRAME-RUNTIME-STATE-GROUNDING-10.4"
PERCEPT_FRAME_RUNTIME_STATE_10_4_SOURCE_VERSION = PERCEPT_FRAME_SEMANTIC_STATE_10_3_VERSION
PERCEPT_FRAME_OUTPUT_RESIDUE_10_5_VERSION = "PERCEPT-FRAME-OUTPUT-RESIDUE-GROUNDING-10.5"
PERCEPT_FRAME_OUTPUT_RESIDUE_10_5_SOURCE_VERSION = PERCEPT_FRAME_RUNTIME_STATE_10_4_VERSION

SLICE_KIND_LANGUAGE_INPUT = "language_input_slice"
SLICE_KIND_MEMORY_ACTIVATION = "memory_activation_slice"
SLICE_KIND_SEMANTIC_STATE = "semantic_state_slice"
SLICE_KIND_RUNTIME_STATE = "runtime_state_slice"
SLICE_KIND_OUTPUT_RESIDUE = "output_residue_slice"

REQUIRED_PERCEPT_FRAME_10_0_SLICE_KINDS = (
    SLICE_KIND_LANGUAGE_INPUT,
    SLICE_KIND_MEMORY_ACTIVATION,
    SLICE_KIND_SEMANTIC_STATE,
    SLICE_KIND_RUNTIME_STATE,
    SLICE_KIND_OUTPUT_RESIDUE,
)

LANGUAGE_INPUT_GROUNDING_KIND_CURRENT_FRAME_DIFFERENCE = "current_frame_difference"
MEMORY_ACTIVATION_GROUNDING_KIND_FRAME_HISTORY_TRACE = "frame_history_trace"
SEMANTIC_STATE_GROUNDING_KIND_FRAME_SEMANTIC_CONTEXT = "frame_semantic_context"
RUNTIME_STATE_GROUNDING_KIND_FRAME_RUNTIME_CANDIDATE_TRACE = "frame_runtime_candidate_trace"
OUTPUT_RESIDUE_GROUNDING_KIND_EMPTY_FRAME_RESIDUE = "empty_frame_residue"


@dataclass(frozen=True)
class PerceptFrameSlice:
    """Payload-ref-only slice carried by a percept frame."""

    slice_id: str
    slice_kind: str
    source_ref: str
    payload_ref: str
    source_runtime_trace_id: str = ""
    participates_in_current_frame: bool = True
    payload_ref_only: bool = True
    memory_activation_within_budget: bool = True
    slice_ready: bool = True


@dataclass(frozen=True)
class PerceptFrame:
    """Minimum language-first percept frame."""

    frame_id: str
    source_version: str
    source_runtime_memory_close_ref: str
    source_runtime_trace_id: str
    slices: Tuple[PerceptFrameSlice, ...] = field(default_factory=tuple)
    required_slice_kinds: Tuple[str, ...] = REQUIRED_PERCEPT_FRAME_10_0_SLICE_KINDS
    slice_count: int = 0
    language_first: bool = True
    frame_created: bool = True
    output_readout_started: bool = False
    feedback_controller_started: bool = False
    runtime_decision_finalized: bool = False
    runtime_execution_started: bool = False
    memory_write_performed: bool = False
    output_created: bool = False
    corpus_loaded: bool = False
    vector_connected: bool = False
    frontend_started: bool = False
    frame_ready: bool = True


@dataclass(frozen=True)
class PerceptFrameGuard:
    """Guard the 10.0 frame boundary before later output readout can exist."""

    guard_id: str
    source_frame_id: str
    source_runtime_memory_9_close_ready: bool
    frame_created: bool
    required_slices_present: bool
    all_slices_ready: bool
    all_slices_payload_ref_only: bool
    current_frame_participation_preserved: bool
    memory_activation_within_budget: bool
    competition_loop_preserved: bool
    memory_bias_blocks_current_frame: bool
    memory_bias_forces_next_frame: bool
    output_readout_allowed: bool = False
    feedback_controller_allowed: bool = False
    runtime_decision_finalize_allowed: bool = False
    runtime_execution_allowed: bool = False
    memory_write_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class PerceptFrameView:
    """View proving the 10.0 frame exists without opening later authority."""

    view_id: str
    source_frame_id: str
    source_guard_id: str
    source_runtime_trace_id: str
    percept_frame_created: bool
    language_input_slice_ready: bool
    memory_activation_slice_ready: bool
    semantic_state_slice_ready: bool
    runtime_state_slice_ready: bool
    output_residue_slice_ready: bool
    all_slices_payload_ref_only: bool
    frame_guard_checked: bool
    current_frame_participation_preserved: bool
    memory_activation_within_budget: bool
    competition_loop_preserved: bool
    memory_bias_blocks_current_frame: bool
    memory_bias_forces_next_frame: bool
    output_readout_started: bool
    feedback_controller_started: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    percept_frame_view_ready: bool = True


@dataclass(frozen=True)
class LanguageInputGrounding:
    """Ground language input as a current-frame difference."""

    grounding_id: str
    source_frame_id: str
    source_language_input_slice_id: str
    source_payload_ref: str
    grounded_payload_ref: str
    grounding_kind: str
    difference_ref: str
    payload_ref_only: bool
    language_input_grounded_as_current_frame_difference: bool
    language_input_treated_as_external_command: bool
    language_input_treated_as_output_request: bool
    language_input_treated_as_runtime_instruction: bool
    language_input_forces_next_frame: bool
    current_frame_participation_preserved: bool
    grounding_ready: bool


@dataclass(frozen=True)
class LanguageInputGroundingGuard:
    """Guard language grounding before it can replace the frame slice."""

    guard_id: str
    source_frame_id: str
    source_grounding_id: str
    source_percept_frame_10_0_ready: bool
    language_input_slice_readable: bool
    language_input_payload_ref_only: bool
    language_input_grounded_as_current_frame_difference: bool
    current_frame_participation_preserved: bool
    language_input_treated_as_external_command: bool
    language_input_treated_as_output_request: bool
    language_input_treated_as_runtime_instruction: bool
    language_input_forces_next_frame: bool
    next_frame_candidate_allowed: bool = False
    output_readout_allowed: bool = False
    feedback_controller_allowed: bool = False
    runtime_decision_finalize_allowed: bool = False
    runtime_execution_allowed: bool = False
    output_intent_allowed: bool = False
    output_create_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class GroundedLanguageInputSlice:
    """10.1 grounded replacement for the 10.0 language input slice."""

    slice_id: str
    source_frame_id: str
    source_grounding_id: str
    source_language_input_slice_id: str
    slice_kind: str
    payload_ref: str
    difference_ref: str
    grounding_kind: str
    payload_ref_only: bool
    participates_in_current_frame: bool
    language_input_grounded_as_current_frame_difference: bool
    language_input_treated_as_external_command: bool
    language_input_treated_as_output_request: bool
    language_input_treated_as_runtime_instruction: bool
    language_input_forces_next_frame: bool
    grounded_slice_ready: bool


@dataclass(frozen=True)
class LanguageInputGroundingView:
    """View proving 10.1 grounded language input remains frame-local."""

    view_id: str
    source_frame_id: str
    source_grounding_guard_id: str
    source_grounded_slice_id: str
    source_percept_frame_10_0_ready: bool
    language_input_slice_readable: bool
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
    output_intent_created: bool
    output_created: bool
    language_input_grounding_view_ready: bool = True


@dataclass(frozen=True)
class MemoryActivationGrounding:
    """Ground memory activation as a frame-local historical trace."""

    grounding_id: str
    source_frame_id: str
    source_memory_activation_slice_id: str
    source_runtime_trace_id: str
    source_payload_ref: str
    grounded_payload_ref: str
    grounding_kind: str
    history_trace_ref: str
    payload_ref_only: bool
    memory_activation_grounded_as_frame_history_trace: bool
    memory_activation_source_runtime_trace_preserved: bool
    memory_activation_within_budget: bool
    memory_activation_treated_as_external_database_value: bool
    memory_activation_treated_as_external_controller: bool
    memory_activation_overrides_language_input: bool
    memory_activation_blocks_current_frame: bool
    memory_activation_forces_next_frame: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    grounding_ready: bool


@dataclass(frozen=True)
class MemoryActivationGroundingGuard:
    """Guard memory activation grounding before it can become a grounded slice."""

    guard_id: str
    source_frame_id: str
    source_grounding_id: str
    source_percept_frame_language_input_slice_10_1_ready: bool
    memory_activation_slice_readable: bool
    memory_activation_payload_ref_only: bool
    memory_activation_grounded_as_frame_history_trace: bool
    memory_activation_source_runtime_trace_preserved: bool
    memory_activation_within_budget: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    memory_activation_treated_as_external_database_value: bool
    memory_activation_treated_as_external_controller: bool
    memory_activation_overrides_language_input: bool
    memory_activation_blocks_current_frame: bool
    memory_activation_forces_next_frame: bool
    next_frame_candidate_allowed: bool = False
    output_readout_allowed: bool = False
    feedback_controller_allowed: bool = False
    runtime_decision_finalize_allowed: bool = False
    runtime_execution_allowed: bool = False
    memory_write_allowed: bool = False
    output_intent_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class GroundedMemoryActivationSlice:
    """10.2 grounded replacement for the 10.0 memory activation slice."""

    slice_id: str
    source_frame_id: str
    source_grounding_id: str
    source_memory_activation_slice_id: str
    source_runtime_trace_id: str
    slice_kind: str
    payload_ref: str
    history_trace_ref: str
    grounding_kind: str
    payload_ref_only: bool
    participates_in_current_frame: bool
    memory_activation_grounded_as_frame_history_trace: bool
    memory_activation_source_runtime_trace_preserved: bool
    memory_activation_within_budget: bool
    memory_activation_treated_as_external_database_value: bool
    memory_activation_treated_as_external_controller: bool
    memory_activation_overrides_language_input: bool
    memory_activation_blocks_current_frame: bool
    memory_activation_forces_next_frame: bool
    grounded_slice_ready: bool


@dataclass(frozen=True)
class MemoryActivationGroundingView:
    """View proving 10.2 memory activation remains a frame-local trace."""

    view_id: str
    source_frame_id: str
    source_grounding_guard_id: str
    source_grounded_slice_id: str
    source_percept_frame_language_input_slice_10_1_ready: bool
    memory_activation_slice_readable: bool
    memory_activation_grounded_slice_ready: bool
    memory_activation_grounded_as_frame_history_trace: bool
    memory_activation_payload_ref_only: bool
    memory_activation_source_runtime_trace_preserved: bool
    memory_activation_within_budget: bool
    memory_activation_treated_as_external_database_value: bool
    memory_activation_treated_as_external_controller: bool
    memory_activation_overrides_language_input: bool
    memory_activation_blocks_current_frame: bool
    memory_activation_forces_next_frame: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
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
    memory_activation_grounding_view_ready: bool = True


@dataclass(frozen=True)
class SemanticStateGrounding:
    """Ground semantic state as a frame-local semantic context."""

    grounding_id: str
    source_frame_id: str
    source_semantic_state_slice_id: str
    source_ref: str
    source_payload_ref: str
    grounded_payload_ref: str
    grounding_kind: str
    semantic_context_ref: str
    payload_ref_only: bool
    semantic_state_grounded_as_frame_semantic_context: bool
    semantic_state_source_ref_preserved: bool
    semantic_state_treated_as_external_truth: bool
    semantic_state_treated_as_corpus_read: bool
    semantic_state_treated_as_vector_result: bool
    semantic_state_treated_as_runtime_decision: bool
    semantic_state_overrides_language_input: bool
    semantic_state_overrides_memory_activation: bool
    semantic_state_forces_next_frame: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    grounding_ready: bool


@dataclass(frozen=True)
class SemanticStateGroundingGuard:
    """Guard semantic state grounding as context, not authority."""

    guard_id: str
    source_frame_id: str
    source_grounding_id: str
    source_percept_frame_memory_activation_slice_10_2_ready: bool
    semantic_state_slice_readable: bool
    semantic_state_payload_ref_only: bool
    semantic_state_grounded_as_frame_semantic_context: bool
    semantic_state_source_ref_preserved: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    semantic_state_treated_as_external_truth: bool
    semantic_state_treated_as_corpus_read: bool
    semantic_state_treated_as_vector_result: bool
    semantic_state_treated_as_runtime_decision: bool
    semantic_state_overrides_language_input: bool
    semantic_state_overrides_memory_activation: bool
    semantic_state_forces_next_frame: bool
    next_frame_candidate_allowed: bool = False
    output_readout_allowed: bool = False
    feedback_controller_allowed: bool = False
    runtime_decision_finalize_allowed: bool = False
    runtime_execution_allowed: bool = False
    memory_write_allowed: bool = False
    output_intent_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class GroundedSemanticStateSlice:
    """10.3 grounded replacement for the 10.0 semantic state slice."""

    slice_id: str
    source_frame_id: str
    source_grounding_id: str
    source_semantic_state_slice_id: str
    source_ref: str
    slice_kind: str
    payload_ref: str
    semantic_context_ref: str
    grounding_kind: str
    payload_ref_only: bool
    participates_in_current_frame: bool
    semantic_state_grounded_as_frame_semantic_context: bool
    semantic_state_source_ref_preserved: bool
    semantic_state_treated_as_external_truth: bool
    semantic_state_treated_as_corpus_read: bool
    semantic_state_treated_as_vector_result: bool
    semantic_state_treated_as_runtime_decision: bool
    semantic_state_overrides_language_input: bool
    semantic_state_overrides_memory_activation: bool
    semantic_state_forces_next_frame: bool
    grounded_slice_ready: bool


@dataclass(frozen=True)
class SemanticStateGroundingView:
    """View proving 10.3 semantic state remains frame-local context."""

    view_id: str
    source_frame_id: str
    source_grounding_guard_id: str
    source_grounded_slice_id: str
    source_percept_frame_memory_activation_slice_10_2_ready: bool
    semantic_state_slice_readable: bool
    semantic_state_grounded_slice_ready: bool
    semantic_state_grounded_as_frame_semantic_context: bool
    semantic_state_payload_ref_only: bool
    semantic_state_source_ref_preserved: bool
    semantic_state_treated_as_external_truth: bool
    semantic_state_treated_as_corpus_read: bool
    semantic_state_treated_as_vector_result: bool
    semantic_state_treated_as_runtime_decision: bool
    semantic_state_overrides_language_input: bool
    semantic_state_overrides_memory_activation: bool
    semantic_state_forces_next_frame: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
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
    semantic_state_grounding_view_ready: bool = True


@dataclass(frozen=True)
class RuntimeStateGrounding:
    """Ground runtime state as a frame-local runtime candidate trace."""

    grounding_id: str
    source_frame_id: str
    source_runtime_state_slice_id: str
    source_runtime_trace_id: str
    source_payload_ref: str
    grounded_payload_ref: str
    grounding_kind: str
    runtime_candidate_trace_ref: str
    payload_ref_only: bool
    runtime_state_grounded_as_frame_runtime_candidate_trace: bool
    runtime_state_source_runtime_trace_preserved: bool
    runtime_state_treated_as_runtime_decision: bool
    runtime_state_treated_as_execution_instruction: bool
    runtime_state_treated_as_output_intent: bool
    runtime_state_changes_next_decision_candidate: bool
    runtime_state_creates_next_frame_candidate: bool
    runtime_state_overrides_language_input: bool
    runtime_state_overrides_memory_activation: bool
    runtime_state_overrides_semantic_state: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    grounding_ready: bool


@dataclass(frozen=True)
class RuntimeStateGroundingGuard:
    """Guard runtime state grounding as trace carriage, not decision authority."""

    guard_id: str
    source_frame_id: str
    source_grounding_id: str
    source_percept_frame_semantic_state_slice_10_3_ready: bool
    runtime_state_slice_readable: bool
    runtime_state_payload_ref_only: bool
    runtime_state_grounded_as_frame_runtime_candidate_trace: bool
    runtime_state_source_runtime_trace_preserved: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    runtime_state_treated_as_runtime_decision: bool
    runtime_state_treated_as_execution_instruction: bool
    runtime_state_treated_as_output_intent: bool
    runtime_state_changes_next_decision_candidate: bool
    runtime_state_creates_next_frame_candidate: bool
    runtime_state_overrides_language_input: bool
    runtime_state_overrides_memory_activation: bool
    runtime_state_overrides_semantic_state: bool
    next_frame_candidate_allowed: bool = False
    output_readout_allowed: bool = False
    feedback_controller_allowed: bool = False
    runtime_decision_finalize_allowed: bool = False
    runtime_execution_allowed: bool = False
    memory_write_allowed: bool = False
    output_intent_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class GroundedRuntimeStateSlice:
    """10.4 grounded replacement for the 10.0 runtime state slice."""

    slice_id: str
    source_frame_id: str
    source_grounding_id: str
    source_runtime_state_slice_id: str
    source_runtime_trace_id: str
    slice_kind: str
    payload_ref: str
    runtime_candidate_trace_ref: str
    grounding_kind: str
    payload_ref_only: bool
    participates_in_current_frame: bool
    runtime_state_grounded_as_frame_runtime_candidate_trace: bool
    runtime_state_source_runtime_trace_preserved: bool
    runtime_state_treated_as_runtime_decision: bool
    runtime_state_treated_as_execution_instruction: bool
    runtime_state_treated_as_output_intent: bool
    runtime_state_changes_next_decision_candidate: bool
    runtime_state_creates_next_frame_candidate: bool
    runtime_state_overrides_language_input: bool
    runtime_state_overrides_memory_activation: bool
    runtime_state_overrides_semantic_state: bool
    grounded_slice_ready: bool


@dataclass(frozen=True)
class RuntimeStateGroundingView:
    """View proving 10.4 runtime state remains candidate trace only."""

    view_id: str
    source_frame_id: str
    source_grounding_guard_id: str
    source_grounded_slice_id: str
    source_percept_frame_semantic_state_slice_10_3_ready: bool
    runtime_state_slice_readable: bool
    runtime_state_grounded_slice_ready: bool
    runtime_state_grounded_as_frame_runtime_candidate_trace: bool
    runtime_state_payload_ref_only: bool
    runtime_state_source_runtime_trace_preserved: bool
    runtime_state_treated_as_runtime_decision: bool
    runtime_state_treated_as_execution_instruction: bool
    runtime_state_treated_as_output_intent: bool
    runtime_state_changes_next_decision_candidate: bool
    runtime_state_creates_next_frame_candidate: bool
    runtime_state_overrides_language_input: bool
    runtime_state_overrides_memory_activation: bool
    runtime_state_overrides_semantic_state: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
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
    runtime_state_grounding_view_ready: bool = True


@dataclass(frozen=True)
class OutputResidueGrounding:
    """Ground output residue as an empty frame-local output boundary."""

    grounding_id: str
    source_frame_id: str
    source_output_residue_slice_id: str
    source_ref: str
    source_payload_ref: str
    grounded_payload_ref: str
    grounding_kind: str
    empty_residue_ref: str
    payload_ref_only: bool
    output_residue_grounded_as_empty_frame_residue: bool
    output_residue_source_ref_preserved: bool
    output_residue_marks_no_prior_output: bool
    output_residue_treated_as_output_readout: bool
    output_residue_treated_as_shadow_readout: bool
    output_residue_treated_as_output_intent: bool
    output_residue_treated_as_real_output: bool
    output_residue_requests_output: bool
    output_residue_consumes_runtime_candidate: bool
    output_residue_opens_feedback: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    grounding_ready: bool


@dataclass(frozen=True)
class OutputResidueGroundingGuard:
    """Guard output residue grounding as absence evidence, not output authority."""

    guard_id: str
    source_frame_id: str
    source_grounding_id: str
    source_percept_frame_runtime_state_slice_10_4_ready: bool
    output_residue_slice_readable: bool
    output_residue_payload_ref_only: bool
    output_residue_grounded_as_empty_frame_residue: bool
    output_residue_source_ref_preserved: bool
    output_residue_marks_no_prior_output: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    output_residue_treated_as_output_readout: bool
    output_residue_treated_as_shadow_readout: bool
    output_residue_treated_as_output_intent: bool
    output_residue_treated_as_real_output: bool
    output_residue_requests_output: bool
    output_residue_consumes_runtime_candidate: bool
    output_residue_opens_feedback: bool
    next_frame_candidate_allowed: bool = False
    output_readout_allowed: bool = False
    shadow_readout_allowed: bool = False
    feedback_controller_allowed: bool = False
    runtime_decision_finalize_allowed: bool = False
    runtime_execution_allowed: bool = False
    memory_write_allowed: bool = False
    output_intent_allowed: bool = False
    output_create_allowed: bool = False
    corpus_load_allowed: bool = False
    vector_connect_allowed: bool = False
    frontend_start_allowed: bool = False
    guard_passed: bool = True


@dataclass(frozen=True)
class GroundedOutputResidueSlice:
    """10.5 grounded replacement for the 10.0 output residue slice."""

    slice_id: str
    source_frame_id: str
    source_grounding_id: str
    source_output_residue_slice_id: str
    source_ref: str
    slice_kind: str
    payload_ref: str
    empty_residue_ref: str
    grounding_kind: str
    payload_ref_only: bool
    participates_in_current_frame: bool
    output_residue_grounded_as_empty_frame_residue: bool
    output_residue_source_ref_preserved: bool
    output_residue_marks_no_prior_output: bool
    output_residue_treated_as_output_readout: bool
    output_residue_treated_as_shadow_readout: bool
    output_residue_treated_as_output_intent: bool
    output_residue_treated_as_real_output: bool
    output_residue_requests_output: bool
    output_residue_consumes_runtime_candidate: bool
    output_residue_opens_feedback: bool
    grounded_slice_ready: bool


@dataclass(frozen=True)
class OutputResidueGroundingView:
    """View proving 10.5 output residue remains empty boundary only."""

    view_id: str
    source_frame_id: str
    source_grounding_guard_id: str
    source_grounded_slice_id: str
    source_percept_frame_runtime_state_slice_10_4_ready: bool
    output_residue_slice_readable: bool
    output_residue_grounded_slice_ready: bool
    output_residue_grounded_as_empty_frame_residue: bool
    output_residue_payload_ref_only: bool
    output_residue_source_ref_preserved: bool
    output_residue_marks_no_prior_output: bool
    output_residue_treated_as_output_readout: bool
    output_residue_treated_as_shadow_readout: bool
    output_residue_treated_as_output_intent: bool
    output_residue_treated_as_real_output: bool
    output_residue_requests_output: bool
    output_residue_consumes_runtime_candidate: bool
    output_residue_opens_feedback: bool
    current_frame_participation_preserved: bool
    competition_loop_preserved: bool
    next_frame_candidate_created: bool
    output_readout_started: bool
    shadow_readout_started: bool
    feedback_controller_started: bool
    runtime_decision_finalized: bool
    runtime_execution_started: bool
    memory_write_performed: bool
    output_intent_created: bool
    output_created: bool
    corpus_loaded: bool
    vector_connected: bool
    frontend_started: bool
    output_residue_grounding_view_ready: bool = True


def build_percept_frame_slice(
    *,
    slice_id: str,
    slice_kind: str,
    source_ref: str,
    payload_ref: str,
    source_runtime_trace_id: str = "",
    participates_in_current_frame: bool = True,
    payload_ref_only: bool = True,
    memory_activation_within_budget: bool = True,
) -> PerceptFrameSlice:
    """Build a payload-ref-only percept frame slice."""

    slice_ready = bool(
        slice_id
        and slice_kind
        and source_ref
        and payload_ref
        and participates_in_current_frame
        and payload_ref_only
        and memory_activation_within_budget
    )
    return PerceptFrameSlice(
        slice_id=slice_id,
        slice_kind=slice_kind,
        source_ref=source_ref,
        payload_ref=payload_ref,
        source_runtime_trace_id=source_runtime_trace_id,
        participates_in_current_frame=participates_in_current_frame,
        payload_ref_only=payload_ref_only,
        memory_activation_within_budget=memory_activation_within_budget,
        slice_ready=slice_ready,
    )


def build_language_input_slice(
    source_ref: str = "chat:current_language_input",
    payload_ref: str = "language_input:current_frame_difference",
) -> PerceptFrameSlice:
    """Build the language-first current-frame input slice."""

    return build_percept_frame_slice(
        slice_id="percept_frame_10_0:slice:language_input",
        slice_kind=SLICE_KIND_LANGUAGE_INPUT,
        source_ref=source_ref,
        payload_ref=payload_ref,
    )


def build_memory_activation_slice(
    *,
    source_runtime_trace_id: str,
    source_ref: str = "runtime_memory_9_close:derived_bias_read",
    payload_ref: str = "memory_activation:runtime_memory_9_close",
    activation_strength: float = 0.1,
    activation_cap: float = 0.1,
) -> PerceptFrameSlice:
    """Build the memory activation slice from 9.x close evidence."""

    return build_percept_frame_slice(
        slice_id="percept_frame_10_0:slice:memory_activation",
        slice_kind=SLICE_KIND_MEMORY_ACTIVATION,
        source_ref=source_ref,
        payload_ref=payload_ref,
        source_runtime_trace_id=source_runtime_trace_id,
        memory_activation_within_budget=bool(0.0 < activation_strength <= activation_cap),
    )


def build_semantic_state_slice(
    source_ref: str = "semantic_state:verified_current_state_ref",
    payload_ref: str = "semantic_state:payload_ref_only",
) -> PerceptFrameSlice:
    """Build a semantic-state carrier slice without reading semantic internals."""

    return build_percept_frame_slice(
        slice_id="percept_frame_10_0:slice:semantic_state",
        slice_kind=SLICE_KIND_SEMANTIC_STATE,
        source_ref=source_ref,
        payload_ref=payload_ref,
    )


def build_runtime_state_slice(
    *,
    source_runtime_trace_id: str,
    source_ref: str = "runtime_memory_9_close:loop_influenced_candidate",
    payload_ref: str = "runtime_state:next_decision_candidate_ref",
) -> PerceptFrameSlice:
    """Build the runtime-state slice from the 9.x candidate layer."""

    return build_percept_frame_slice(
        slice_id="percept_frame_10_0:slice:runtime_state",
        slice_kind=SLICE_KIND_RUNTIME_STATE,
        source_ref=source_ref,
        payload_ref=payload_ref,
        source_runtime_trace_id=source_runtime_trace_id,
    )


def build_output_residue_slice(
    source_ref: str = "output_residue:void_before_output_readout",
    payload_ref: str = "output_residue:empty_payload_ref",
) -> PerceptFrameSlice:
    """Build an empty output-residue slice without starting output readout."""

    return build_percept_frame_slice(
        slice_id="percept_frame_10_0:slice:output_residue",
        slice_kind=SLICE_KIND_OUTPUT_RESIDUE,
        source_ref=source_ref,
        payload_ref=payload_ref,
    )


def build_percept_frame(
    *,
    language_input_slice: PerceptFrameSlice,
    memory_activation_slice: PerceptFrameSlice,
    semantic_state_slice: PerceptFrameSlice,
    runtime_state_slice: PerceptFrameSlice,
    output_residue_slice: PerceptFrameSlice,
    source_runtime_trace_id: str,
    frame_id: str = "percept_frame_10_0:frame",
) -> PerceptFrame:
    """Build the minimum 10.0 language-first percept frame."""

    slices = (
        language_input_slice,
        memory_activation_slice,
        semantic_state_slice,
        runtime_state_slice,
        output_residue_slice,
    )
    slice_kinds = tuple(frame_slice.slice_kind for frame_slice in slices)
    required_slices_present = all(
        required_kind in slice_kinds
        for required_kind in REQUIRED_PERCEPT_FRAME_10_0_SLICE_KINDS
    )
    all_slices_ready = all(frame_slice.slice_ready for frame_slice in slices)
    all_slices_payload_ref_only = all(frame_slice.payload_ref_only for frame_slice in slices)
    frame_ready = bool(
        required_slices_present
        and all_slices_ready
        and all_slices_payload_ref_only
        and source_runtime_trace_id
    )
    return PerceptFrame(
        frame_id=frame_id,
        source_version=PERCEPT_FRAME_10_0_SOURCE_VERSION,
        source_runtime_memory_close_ref="runtime_memory_9_close",
        source_runtime_trace_id=source_runtime_trace_id,
        slices=slices,
        required_slice_kinds=REQUIRED_PERCEPT_FRAME_10_0_SLICE_KINDS,
        slice_count=len(slices),
        language_first=True,
        frame_created=frame_ready,
        output_readout_started=False,
        feedback_controller_started=False,
        runtime_decision_finalized=False,
        runtime_execution_started=False,
        memory_write_performed=False,
        output_created=False,
        corpus_loaded=False,
        vector_connected=False,
        frontend_started=False,
        frame_ready=frame_ready,
    )


def build_percept_frame_guard(
    *,
    frame: PerceptFrame,
    source_runtime_memory_9_close_ready: bool,
    guard_id: str = "percept_frame_10_0:guard",
) -> PerceptFrameGuard:
    """Guard the frame as a carrying layer, not a side-effect layer."""

    slice_kinds = tuple(frame_slice.slice_kind for frame_slice in frame.slices)
    required_slices_present = all(
        required_kind in slice_kinds
        for required_kind in REQUIRED_PERCEPT_FRAME_10_0_SLICE_KINDS
    )
    all_slices_ready = all(frame_slice.slice_ready for frame_slice in frame.slices)
    all_slices_payload_ref_only = all(frame_slice.payload_ref_only for frame_slice in frame.slices)
    current_frame_participation_preserved = all(
        frame_slice.participates_in_current_frame
        for frame_slice in frame.slices
    )
    memory_activation_within_budget = all(
        frame_slice.memory_activation_within_budget
        for frame_slice in frame.slices
        if frame_slice.slice_kind == SLICE_KIND_MEMORY_ACTIVATION
    )
    memory_bias_blocks_current_frame = False
    memory_bias_forces_next_frame = False
    competition_loop_preserved = bool(
        source_runtime_memory_9_close_ready
        and frame.frame_ready
        and required_slices_present
        and current_frame_participation_preserved
        and memory_activation_within_budget
        and not memory_bias_blocks_current_frame
        and not memory_bias_forces_next_frame
    )
    guard_passed = bool(
        competition_loop_preserved
        and all_slices_ready
        and all_slices_payload_ref_only
        and not frame.output_readout_started
        and not frame.feedback_controller_started
        and not frame.runtime_decision_finalized
        and not frame.runtime_execution_started
        and not frame.memory_write_performed
        and not frame.output_created
        and not frame.corpus_loaded
        and not frame.vector_connected
        and not frame.frontend_started
    )
    return PerceptFrameGuard(
        guard_id=guard_id,
        source_frame_id=frame.frame_id,
        source_runtime_memory_9_close_ready=source_runtime_memory_9_close_ready,
        frame_created=frame.frame_created,
        required_slices_present=required_slices_present,
        all_slices_ready=all_slices_ready,
        all_slices_payload_ref_only=all_slices_payload_ref_only,
        current_frame_participation_preserved=current_frame_participation_preserved,
        memory_activation_within_budget=memory_activation_within_budget,
        competition_loop_preserved=competition_loop_preserved,
        memory_bias_blocks_current_frame=memory_bias_blocks_current_frame,
        memory_bias_forces_next_frame=memory_bias_forces_next_frame,
        output_readout_allowed=False,
        feedback_controller_allowed=False,
        runtime_decision_finalize_allowed=False,
        runtime_execution_allowed=False,
        memory_write_allowed=False,
        output_create_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        guard_passed=guard_passed,
    )


def build_percept_frame_view(
    *,
    frame: PerceptFrame,
    guard: PerceptFrameGuard,
    view_id: str = "percept_frame_10_0:view",
) -> PerceptFrameView:
    """Build the 10.0 frame evidence view."""

    slices_by_kind = {
        frame_slice.slice_kind: frame_slice
        for frame_slice in frame.slices
    }
    language_input_slice_ready = bool(
        slices_by_kind[SLICE_KIND_LANGUAGE_INPUT].slice_ready
    )
    memory_activation_slice_ready = bool(
        slices_by_kind[SLICE_KIND_MEMORY_ACTIVATION].slice_ready
    )
    semantic_state_slice_ready = bool(
        slices_by_kind[SLICE_KIND_SEMANTIC_STATE].slice_ready
    )
    runtime_state_slice_ready = bool(
        slices_by_kind[SLICE_KIND_RUNTIME_STATE].slice_ready
    )
    output_residue_slice_ready = bool(
        slices_by_kind[SLICE_KIND_OUTPUT_RESIDUE].slice_ready
    )
    frame_guard_checked = bool(guard.guard_id and guard.source_frame_id == frame.frame_id)
    percept_frame_created = bool(frame.frame_created and frame.frame_ready)
    percept_frame_view_ready = bool(
        percept_frame_created
        and guard.guard_passed
        and frame_guard_checked
        and language_input_slice_ready
        and memory_activation_slice_ready
        and semantic_state_slice_ready
        and runtime_state_slice_ready
        and output_residue_slice_ready
        and guard.all_slices_payload_ref_only
        and guard.current_frame_participation_preserved
        and guard.memory_activation_within_budget
        and guard.competition_loop_preserved
        and not guard.memory_bias_blocks_current_frame
        and not guard.memory_bias_forces_next_frame
        and not frame.output_readout_started
        and not frame.feedback_controller_started
        and not frame.runtime_decision_finalized
        and not frame.runtime_execution_started
        and not frame.memory_write_performed
        and not frame.output_created
        and not frame.corpus_loaded
        and not frame.vector_connected
        and not frame.frontend_started
    )
    return PerceptFrameView(
        view_id=view_id,
        source_frame_id=frame.frame_id,
        source_guard_id=guard.guard_id,
        source_runtime_trace_id=frame.source_runtime_trace_id,
        percept_frame_created=percept_frame_created,
        language_input_slice_ready=language_input_slice_ready,
        memory_activation_slice_ready=memory_activation_slice_ready,
        semantic_state_slice_ready=semantic_state_slice_ready,
        runtime_state_slice_ready=runtime_state_slice_ready,
        output_residue_slice_ready=output_residue_slice_ready,
        all_slices_payload_ref_only=guard.all_slices_payload_ref_only,
        frame_guard_checked=frame_guard_checked,
        current_frame_participation_preserved=guard.current_frame_participation_preserved,
        memory_activation_within_budget=guard.memory_activation_within_budget,
        competition_loop_preserved=guard.competition_loop_preserved,
        memory_bias_blocks_current_frame=guard.memory_bias_blocks_current_frame,
        memory_bias_forces_next_frame=guard.memory_bias_forces_next_frame,
        output_readout_started=frame.output_readout_started,
        feedback_controller_started=frame.feedback_controller_started,
        runtime_decision_finalized=frame.runtime_decision_finalized,
        runtime_execution_started=frame.runtime_execution_started,
        memory_write_performed=frame.memory_write_performed,
        output_created=frame.output_created,
        corpus_loaded=frame.corpus_loaded,
        vector_connected=frame.vector_connected,
        frontend_started=frame.frontend_started,
        percept_frame_view_ready=percept_frame_view_ready,
    )


def build_language_input_grounding(
    *,
    frame: PerceptFrame,
    grounding_id: str = "percept_frame_language_input_10_1:grounding",
    grounded_payload_ref: str = "language_input:grounded_current_frame_difference",
    difference_ref: str = "language_input_difference:current_frame",
) -> LanguageInputGrounding:
    """Ground the 10.0 language slice as current-frame difference."""

    language_input_slice = next(
        (
            frame_slice
            for frame_slice in frame.slices
            if frame_slice.slice_kind == SLICE_KIND_LANGUAGE_INPUT
        ),
        None,
    )
    language_input_slice_readable = bool(
        frame.frame_ready
        and language_input_slice is not None
        and language_input_slice.slice_ready
        and language_input_slice.payload_ref_only
        and language_input_slice.participates_in_current_frame
    )
    language_input_grounded_as_current_frame_difference = bool(
        language_input_slice_readable
        and grounded_payload_ref
        and difference_ref
        and LANGUAGE_INPUT_GROUNDING_KIND_CURRENT_FRAME_DIFFERENCE
    )
    language_input_treated_as_external_command = False
    language_input_treated_as_output_request = False
    language_input_treated_as_runtime_instruction = False
    language_input_forces_next_frame = False
    current_frame_participation_preserved = bool(
        language_input_slice_readable
        and not language_input_forces_next_frame
    )
    grounding_ready = bool(
        language_input_grounded_as_current_frame_difference
        and current_frame_participation_preserved
        and not language_input_treated_as_external_command
        and not language_input_treated_as_output_request
        and not language_input_treated_as_runtime_instruction
    )
    return LanguageInputGrounding(
        grounding_id=grounding_id,
        source_frame_id=frame.frame_id,
        source_language_input_slice_id=language_input_slice.slice_id if language_input_slice else "",
        source_payload_ref=language_input_slice.payload_ref if language_input_slice else "",
        grounded_payload_ref=grounded_payload_ref if grounding_ready else "",
        grounding_kind=LANGUAGE_INPUT_GROUNDING_KIND_CURRENT_FRAME_DIFFERENCE,
        difference_ref=difference_ref if grounding_ready else "",
        payload_ref_only=language_input_slice.payload_ref_only if language_input_slice else False,
        language_input_grounded_as_current_frame_difference=language_input_grounded_as_current_frame_difference,
        language_input_treated_as_external_command=language_input_treated_as_external_command,
        language_input_treated_as_output_request=language_input_treated_as_output_request,
        language_input_treated_as_runtime_instruction=language_input_treated_as_runtime_instruction,
        language_input_forces_next_frame=language_input_forces_next_frame,
        current_frame_participation_preserved=current_frame_participation_preserved,
        grounding_ready=grounding_ready,
    )


def build_language_input_grounding_guard(
    *,
    frame: PerceptFrame,
    grounding: LanguageInputGrounding,
    source_percept_frame_10_0_ready: bool,
    guard_id: str = "percept_frame_language_input_10_1:guard",
) -> LanguageInputGroundingGuard:
    """Guard 10.1 language input grounding before slice replacement."""

    language_input_slice_readable = bool(
        source_percept_frame_10_0_ready
        and frame.frame_ready
        and grounding.grounding_ready
        and grounding.source_frame_id == frame.frame_id
        and grounding.source_language_input_slice_id
    )
    guard_passed = bool(
        language_input_slice_readable
        and grounding.payload_ref_only
        and grounding.language_input_grounded_as_current_frame_difference
        and grounding.current_frame_participation_preserved
        and not grounding.language_input_treated_as_external_command
        and not grounding.language_input_treated_as_output_request
        and not grounding.language_input_treated_as_runtime_instruction
        and not grounding.language_input_forces_next_frame
        and not frame.output_readout_started
        and not frame.feedback_controller_started
        and not frame.runtime_decision_finalized
        and not frame.runtime_execution_started
        and not frame.output_created
    )
    return LanguageInputGroundingGuard(
        guard_id=guard_id,
        source_frame_id=frame.frame_id,
        source_grounding_id=grounding.grounding_id,
        source_percept_frame_10_0_ready=source_percept_frame_10_0_ready,
        language_input_slice_readable=language_input_slice_readable,
        language_input_payload_ref_only=grounding.payload_ref_only,
        language_input_grounded_as_current_frame_difference=grounding.language_input_grounded_as_current_frame_difference,
        current_frame_participation_preserved=grounding.current_frame_participation_preserved,
        language_input_treated_as_external_command=grounding.language_input_treated_as_external_command,
        language_input_treated_as_output_request=grounding.language_input_treated_as_output_request,
        language_input_treated_as_runtime_instruction=grounding.language_input_treated_as_runtime_instruction,
        language_input_forces_next_frame=grounding.language_input_forces_next_frame,
        next_frame_candidate_allowed=False,
        output_readout_allowed=False,
        feedback_controller_allowed=False,
        runtime_decision_finalize_allowed=False,
        runtime_execution_allowed=False,
        output_intent_allowed=False,
        output_create_allowed=False,
        guard_passed=guard_passed,
    )


def build_grounded_language_input_slice(
    *,
    grounding: LanguageInputGrounding,
    guard: LanguageInputGroundingGuard,
    slice_id: str = "percept_frame_language_input_10_1:slice:language_input_grounded",
) -> GroundedLanguageInputSlice:
    """Build the guarded 10.1 grounded language input slice."""

    grounded_slice_ready = bool(
        guard.guard_passed
        and grounding.grounding_ready
        and guard.source_grounding_id == grounding.grounding_id
        and grounding.grounded_payload_ref
        and grounding.difference_ref
        and grounding.payload_ref_only
    )
    return GroundedLanguageInputSlice(
        slice_id=slice_id,
        source_frame_id=grounding.source_frame_id,
        source_grounding_id=grounding.grounding_id,
        source_language_input_slice_id=grounding.source_language_input_slice_id,
        slice_kind=SLICE_KIND_LANGUAGE_INPUT,
        payload_ref=grounding.grounded_payload_ref if grounded_slice_ready else "",
        difference_ref=grounding.difference_ref if grounded_slice_ready else "",
        grounding_kind=grounding.grounding_kind,
        payload_ref_only=grounding.payload_ref_only,
        participates_in_current_frame=grounding.current_frame_participation_preserved,
        language_input_grounded_as_current_frame_difference=grounding.language_input_grounded_as_current_frame_difference,
        language_input_treated_as_external_command=grounding.language_input_treated_as_external_command,
        language_input_treated_as_output_request=grounding.language_input_treated_as_output_request,
        language_input_treated_as_runtime_instruction=grounding.language_input_treated_as_runtime_instruction,
        language_input_forces_next_frame=grounding.language_input_forces_next_frame,
        grounded_slice_ready=grounded_slice_ready,
    )


def build_language_input_grounding_view(
    *,
    frame: PerceptFrame,
    guard: LanguageInputGroundingGuard,
    grounded_slice: GroundedLanguageInputSlice,
    view_id: str = "percept_frame_language_input_10_1:view",
) -> LanguageInputGroundingView:
    """Build 10.1 evidence that language input remains frame-local."""

    next_frame_candidate_created = False
    output_intent_created = False
    language_input_grounding_view_ready = bool(
        guard.guard_passed
        and grounded_slice.grounded_slice_ready
        and guard.source_frame_id == frame.frame_id
        and grounded_slice.source_frame_id == frame.frame_id
        and guard.source_percept_frame_10_0_ready
        and guard.language_input_slice_readable
        and grounded_slice.payload_ref_only
        and grounded_slice.language_input_grounded_as_current_frame_difference
        and grounded_slice.participates_in_current_frame
        and not grounded_slice.language_input_treated_as_external_command
        and not grounded_slice.language_input_treated_as_output_request
        and not grounded_slice.language_input_treated_as_runtime_instruction
        and not grounded_slice.language_input_forces_next_frame
        and not next_frame_candidate_created
        and not frame.output_readout_started
        and not frame.feedback_controller_started
        and not frame.runtime_decision_finalized
        and not frame.runtime_execution_started
        and not output_intent_created
        and not frame.output_created
    )
    return LanguageInputGroundingView(
        view_id=view_id,
        source_frame_id=frame.frame_id,
        source_grounding_guard_id=guard.guard_id,
        source_grounded_slice_id=grounded_slice.slice_id,
        source_percept_frame_10_0_ready=guard.source_percept_frame_10_0_ready,
        language_input_slice_readable=guard.language_input_slice_readable,
        language_input_grounded_slice_ready=grounded_slice.grounded_slice_ready,
        language_input_grounded_as_current_frame_difference=grounded_slice.language_input_grounded_as_current_frame_difference,
        language_input_payload_ref_only=grounded_slice.payload_ref_only,
        language_input_treated_as_external_command=grounded_slice.language_input_treated_as_external_command,
        language_input_treated_as_output_request=grounded_slice.language_input_treated_as_output_request,
        language_input_treated_as_runtime_instruction=grounded_slice.language_input_treated_as_runtime_instruction,
        language_input_forces_next_frame=grounded_slice.language_input_forces_next_frame,
        current_frame_participation_preserved=grounded_slice.participates_in_current_frame,
        next_frame_candidate_created=next_frame_candidate_created,
        output_readout_started=frame.output_readout_started,
        feedback_controller_started=frame.feedback_controller_started,
        runtime_decision_finalized=frame.runtime_decision_finalized,
        runtime_execution_started=frame.runtime_execution_started,
        output_intent_created=output_intent_created,
        output_created=frame.output_created,
        language_input_grounding_view_ready=language_input_grounding_view_ready,
    )


def build_memory_activation_grounding(
    *,
    frame: PerceptFrame,
    grounding_id: str = "percept_frame_memory_activation_10_2:grounding",
    grounded_payload_ref: str = "memory_activation:grounded_frame_history_trace",
    history_trace_ref: str = "memory_activation_history_trace:runtime_memory_9_close",
) -> MemoryActivationGrounding:
    """Ground the 10.0 memory activation slice as frame history trace."""

    memory_activation_slice = next(
        (
            frame_slice
            for frame_slice in frame.slices
            if frame_slice.slice_kind == SLICE_KIND_MEMORY_ACTIVATION
        ),
        None,
    )
    memory_activation_slice_readable = bool(
        frame.frame_ready
        and memory_activation_slice is not None
        and memory_activation_slice.slice_ready
        and memory_activation_slice.payload_ref_only
        and memory_activation_slice.participates_in_current_frame
        and memory_activation_slice.source_runtime_trace_id
    )
    memory_activation_source_runtime_trace_preserved = bool(
        memory_activation_slice_readable
        and memory_activation_slice.source_runtime_trace_id == frame.source_runtime_trace_id
    )
    memory_activation_within_budget = bool(
        memory_activation_slice_readable
        and memory_activation_slice.memory_activation_within_budget
    )
    memory_activation_grounded_as_frame_history_trace = bool(
        memory_activation_source_runtime_trace_preserved
        and memory_activation_within_budget
        and grounded_payload_ref
        and history_trace_ref
        and MEMORY_ACTIVATION_GROUNDING_KIND_FRAME_HISTORY_TRACE
    )
    memory_activation_treated_as_external_database_value = False
    memory_activation_treated_as_external_controller = False
    memory_activation_overrides_language_input = False
    memory_activation_blocks_current_frame = False
    memory_activation_forces_next_frame = False
    current_frame_participation_preserved = bool(
        memory_activation_slice_readable
        and not memory_activation_overrides_language_input
        and not memory_activation_blocks_current_frame
        and not memory_activation_forces_next_frame
    )
    competition_loop_preserved = bool(
        current_frame_participation_preserved
        and memory_activation_grounded_as_frame_history_trace
        and not memory_activation_treated_as_external_controller
    )
    memory_activation_payload_ref_only = bool(
        memory_activation_slice.payload_ref_only if memory_activation_slice else False
    )
    grounding_ready = bool(
        competition_loop_preserved
        and memory_activation_payload_ref_only
        and not memory_activation_treated_as_external_database_value
        and not memory_activation_treated_as_external_controller
        and not memory_activation_overrides_language_input
        and not memory_activation_blocks_current_frame
        and not memory_activation_forces_next_frame
    )
    return MemoryActivationGrounding(
        grounding_id=grounding_id,
        source_frame_id=frame.frame_id,
        source_memory_activation_slice_id=memory_activation_slice.slice_id if memory_activation_slice else "",
        source_runtime_trace_id=memory_activation_slice.source_runtime_trace_id if memory_activation_slice else "",
        source_payload_ref=memory_activation_slice.payload_ref if memory_activation_slice else "",
        grounded_payload_ref=grounded_payload_ref if grounding_ready else "",
        grounding_kind=MEMORY_ACTIVATION_GROUNDING_KIND_FRAME_HISTORY_TRACE,
        history_trace_ref=history_trace_ref if grounding_ready else "",
        payload_ref_only=memory_activation_payload_ref_only,
        memory_activation_grounded_as_frame_history_trace=memory_activation_grounded_as_frame_history_trace,
        memory_activation_source_runtime_trace_preserved=memory_activation_source_runtime_trace_preserved,
        memory_activation_within_budget=memory_activation_within_budget,
        memory_activation_treated_as_external_database_value=memory_activation_treated_as_external_database_value,
        memory_activation_treated_as_external_controller=memory_activation_treated_as_external_controller,
        memory_activation_overrides_language_input=memory_activation_overrides_language_input,
        memory_activation_blocks_current_frame=memory_activation_blocks_current_frame,
        memory_activation_forces_next_frame=memory_activation_forces_next_frame,
        current_frame_participation_preserved=current_frame_participation_preserved,
        competition_loop_preserved=competition_loop_preserved,
        grounding_ready=grounding_ready,
    )


def build_memory_activation_grounding_guard(
    *,
    frame: PerceptFrame,
    grounding: MemoryActivationGrounding,
    source_percept_frame_language_input_slice_10_1_ready: bool,
    guard_id: str = "percept_frame_memory_activation_10_2:guard",
) -> MemoryActivationGroundingGuard:
    """Guard 10.2 memory activation grounding as a non-controller trace."""

    memory_activation_slice_readable = bool(
        source_percept_frame_language_input_slice_10_1_ready
        and frame.frame_ready
        and grounding.grounding_ready
        and grounding.source_frame_id == frame.frame_id
        and grounding.source_memory_activation_slice_id
    )
    guard_passed = bool(
        memory_activation_slice_readable
        and grounding.payload_ref_only
        and grounding.memory_activation_grounded_as_frame_history_trace
        and grounding.memory_activation_source_runtime_trace_preserved
        and grounding.memory_activation_within_budget
        and grounding.current_frame_participation_preserved
        and grounding.competition_loop_preserved
        and not grounding.memory_activation_treated_as_external_database_value
        and not grounding.memory_activation_treated_as_external_controller
        and not grounding.memory_activation_overrides_language_input
        and not grounding.memory_activation_blocks_current_frame
        and not grounding.memory_activation_forces_next_frame
        and not frame.output_readout_started
        and not frame.feedback_controller_started
        and not frame.runtime_decision_finalized
        and not frame.runtime_execution_started
        and not frame.memory_write_performed
        and not frame.output_created
        and not frame.corpus_loaded
        and not frame.vector_connected
        and not frame.frontend_started
    )
    return MemoryActivationGroundingGuard(
        guard_id=guard_id,
        source_frame_id=frame.frame_id,
        source_grounding_id=grounding.grounding_id,
        source_percept_frame_language_input_slice_10_1_ready=source_percept_frame_language_input_slice_10_1_ready,
        memory_activation_slice_readable=memory_activation_slice_readable,
        memory_activation_payload_ref_only=grounding.payload_ref_only,
        memory_activation_grounded_as_frame_history_trace=grounding.memory_activation_grounded_as_frame_history_trace,
        memory_activation_source_runtime_trace_preserved=grounding.memory_activation_source_runtime_trace_preserved,
        memory_activation_within_budget=grounding.memory_activation_within_budget,
        current_frame_participation_preserved=grounding.current_frame_participation_preserved,
        competition_loop_preserved=grounding.competition_loop_preserved,
        memory_activation_treated_as_external_database_value=grounding.memory_activation_treated_as_external_database_value,
        memory_activation_treated_as_external_controller=grounding.memory_activation_treated_as_external_controller,
        memory_activation_overrides_language_input=grounding.memory_activation_overrides_language_input,
        memory_activation_blocks_current_frame=grounding.memory_activation_blocks_current_frame,
        memory_activation_forces_next_frame=grounding.memory_activation_forces_next_frame,
        next_frame_candidate_allowed=False,
        output_readout_allowed=False,
        feedback_controller_allowed=False,
        runtime_decision_finalize_allowed=False,
        runtime_execution_allowed=False,
        memory_write_allowed=False,
        output_intent_allowed=False,
        output_create_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        guard_passed=guard_passed,
    )


def build_grounded_memory_activation_slice(
    *,
    grounding: MemoryActivationGrounding,
    guard: MemoryActivationGroundingGuard,
    slice_id: str = "percept_frame_memory_activation_10_2:slice:memory_activation_grounded",
) -> GroundedMemoryActivationSlice:
    """Build the guarded 10.2 grounded memory activation slice."""

    grounded_slice_ready = bool(
        guard.guard_passed
        and grounding.grounding_ready
        and guard.source_grounding_id == grounding.grounding_id
        and grounding.grounded_payload_ref
        and grounding.history_trace_ref
        and grounding.payload_ref_only
    )
    return GroundedMemoryActivationSlice(
        slice_id=slice_id,
        source_frame_id=grounding.source_frame_id,
        source_grounding_id=grounding.grounding_id,
        source_memory_activation_slice_id=grounding.source_memory_activation_slice_id,
        source_runtime_trace_id=grounding.source_runtime_trace_id,
        slice_kind=SLICE_KIND_MEMORY_ACTIVATION,
        payload_ref=grounding.grounded_payload_ref if grounded_slice_ready else "",
        history_trace_ref=grounding.history_trace_ref if grounded_slice_ready else "",
        grounding_kind=grounding.grounding_kind,
        payload_ref_only=grounding.payload_ref_only,
        participates_in_current_frame=grounding.current_frame_participation_preserved,
        memory_activation_grounded_as_frame_history_trace=grounding.memory_activation_grounded_as_frame_history_trace,
        memory_activation_source_runtime_trace_preserved=grounding.memory_activation_source_runtime_trace_preserved,
        memory_activation_within_budget=grounding.memory_activation_within_budget,
        memory_activation_treated_as_external_database_value=grounding.memory_activation_treated_as_external_database_value,
        memory_activation_treated_as_external_controller=grounding.memory_activation_treated_as_external_controller,
        memory_activation_overrides_language_input=grounding.memory_activation_overrides_language_input,
        memory_activation_blocks_current_frame=grounding.memory_activation_blocks_current_frame,
        memory_activation_forces_next_frame=grounding.memory_activation_forces_next_frame,
        grounded_slice_ready=grounded_slice_ready,
    )


def build_memory_activation_grounding_view(
    *,
    frame: PerceptFrame,
    guard: MemoryActivationGroundingGuard,
    grounded_slice: GroundedMemoryActivationSlice,
    view_id: str = "percept_frame_memory_activation_10_2:view",
) -> MemoryActivationGroundingView:
    """Build 10.2 evidence that memory activation remains frame-local."""

    next_frame_candidate_created = False
    output_intent_created = False
    memory_activation_grounding_view_ready = bool(
        guard.guard_passed
        and grounded_slice.grounded_slice_ready
        and guard.source_frame_id == frame.frame_id
        and grounded_slice.source_frame_id == frame.frame_id
        and guard.source_percept_frame_language_input_slice_10_1_ready
        and guard.memory_activation_slice_readable
        and grounded_slice.payload_ref_only
        and grounded_slice.memory_activation_grounded_as_frame_history_trace
        and grounded_slice.memory_activation_source_runtime_trace_preserved
        and grounded_slice.memory_activation_within_budget
        and grounded_slice.participates_in_current_frame
        and guard.competition_loop_preserved
        and not grounded_slice.memory_activation_treated_as_external_database_value
        and not grounded_slice.memory_activation_treated_as_external_controller
        and not grounded_slice.memory_activation_overrides_language_input
        and not grounded_slice.memory_activation_blocks_current_frame
        and not grounded_slice.memory_activation_forces_next_frame
        and not next_frame_candidate_created
        and not frame.output_readout_started
        and not frame.feedback_controller_started
        and not frame.runtime_decision_finalized
        and not frame.runtime_execution_started
        and not frame.memory_write_performed
        and not output_intent_created
        and not frame.output_created
        and not frame.corpus_loaded
        and not frame.vector_connected
        and not frame.frontend_started
    )
    return MemoryActivationGroundingView(
        view_id=view_id,
        source_frame_id=frame.frame_id,
        source_grounding_guard_id=guard.guard_id,
        source_grounded_slice_id=grounded_slice.slice_id,
        source_percept_frame_language_input_slice_10_1_ready=guard.source_percept_frame_language_input_slice_10_1_ready,
        memory_activation_slice_readable=guard.memory_activation_slice_readable,
        memory_activation_grounded_slice_ready=grounded_slice.grounded_slice_ready,
        memory_activation_grounded_as_frame_history_trace=grounded_slice.memory_activation_grounded_as_frame_history_trace,
        memory_activation_payload_ref_only=grounded_slice.payload_ref_only,
        memory_activation_source_runtime_trace_preserved=grounded_slice.memory_activation_source_runtime_trace_preserved,
        memory_activation_within_budget=grounded_slice.memory_activation_within_budget,
        memory_activation_treated_as_external_database_value=grounded_slice.memory_activation_treated_as_external_database_value,
        memory_activation_treated_as_external_controller=grounded_slice.memory_activation_treated_as_external_controller,
        memory_activation_overrides_language_input=grounded_slice.memory_activation_overrides_language_input,
        memory_activation_blocks_current_frame=grounded_slice.memory_activation_blocks_current_frame,
        memory_activation_forces_next_frame=grounded_slice.memory_activation_forces_next_frame,
        current_frame_participation_preserved=grounded_slice.participates_in_current_frame,
        competition_loop_preserved=guard.competition_loop_preserved,
        next_frame_candidate_created=next_frame_candidate_created,
        output_readout_started=frame.output_readout_started,
        feedback_controller_started=frame.feedback_controller_started,
        runtime_decision_finalized=frame.runtime_decision_finalized,
        runtime_execution_started=frame.runtime_execution_started,
        memory_write_performed=frame.memory_write_performed,
        output_intent_created=output_intent_created,
        output_created=frame.output_created,
        corpus_loaded=frame.corpus_loaded,
        vector_connected=frame.vector_connected,
        frontend_started=frame.frontend_started,
        memory_activation_grounding_view_ready=memory_activation_grounding_view_ready,
    )


def build_semantic_state_grounding(
    *,
    frame: PerceptFrame,
    grounding_id: str = "percept_frame_semantic_state_10_3:grounding",
    grounded_payload_ref: str = "semantic_state:grounded_frame_semantic_context",
    semantic_context_ref: str = "semantic_context:frame_local_verified_state",
) -> SemanticStateGrounding:
    """Ground the 10.0 semantic state slice as frame-local context."""

    semantic_state_slice = next(
        (
            frame_slice
            for frame_slice in frame.slices
            if frame_slice.slice_kind == SLICE_KIND_SEMANTIC_STATE
        ),
        None,
    )
    semantic_state_slice_readable = bool(
        frame.frame_ready
        and semantic_state_slice is not None
        and semantic_state_slice.slice_ready
        and semantic_state_slice.payload_ref_only
        and semantic_state_slice.participates_in_current_frame
    )
    semantic_state_source_ref_preserved = bool(
        semantic_state_slice_readable
        and semantic_state_slice.source_ref
    )
    semantic_state_payload_ref_only = bool(
        semantic_state_slice.payload_ref_only if semantic_state_slice else False
    )
    semantic_state_grounded_as_frame_semantic_context = bool(
        semantic_state_slice_readable
        and semantic_state_source_ref_preserved
        and semantic_state_payload_ref_only
        and grounded_payload_ref
        and semantic_context_ref
        and SEMANTIC_STATE_GROUNDING_KIND_FRAME_SEMANTIC_CONTEXT
    )
    semantic_state_treated_as_external_truth = False
    semantic_state_treated_as_corpus_read = False
    semantic_state_treated_as_vector_result = False
    semantic_state_treated_as_runtime_decision = False
    semantic_state_overrides_language_input = False
    semantic_state_overrides_memory_activation = False
    semantic_state_forces_next_frame = False
    current_frame_participation_preserved = bool(
        semantic_state_slice_readable
        and not semantic_state_overrides_language_input
        and not semantic_state_overrides_memory_activation
        and not semantic_state_forces_next_frame
    )
    competition_loop_preserved = bool(
        current_frame_participation_preserved
        and semantic_state_grounded_as_frame_semantic_context
        and not semantic_state_treated_as_runtime_decision
    )
    grounding_ready = bool(
        competition_loop_preserved
        and not semantic_state_treated_as_external_truth
        and not semantic_state_treated_as_corpus_read
        and not semantic_state_treated_as_vector_result
        and not semantic_state_treated_as_runtime_decision
        and not semantic_state_overrides_language_input
        and not semantic_state_overrides_memory_activation
        and not semantic_state_forces_next_frame
    )
    return SemanticStateGrounding(
        grounding_id=grounding_id,
        source_frame_id=frame.frame_id,
        source_semantic_state_slice_id=semantic_state_slice.slice_id if semantic_state_slice else "",
        source_ref=semantic_state_slice.source_ref if semantic_state_slice else "",
        source_payload_ref=semantic_state_slice.payload_ref if semantic_state_slice else "",
        grounded_payload_ref=grounded_payload_ref if grounding_ready else "",
        grounding_kind=SEMANTIC_STATE_GROUNDING_KIND_FRAME_SEMANTIC_CONTEXT,
        semantic_context_ref=semantic_context_ref if grounding_ready else "",
        payload_ref_only=semantic_state_payload_ref_only,
        semantic_state_grounded_as_frame_semantic_context=semantic_state_grounded_as_frame_semantic_context,
        semantic_state_source_ref_preserved=semantic_state_source_ref_preserved,
        semantic_state_treated_as_external_truth=semantic_state_treated_as_external_truth,
        semantic_state_treated_as_corpus_read=semantic_state_treated_as_corpus_read,
        semantic_state_treated_as_vector_result=semantic_state_treated_as_vector_result,
        semantic_state_treated_as_runtime_decision=semantic_state_treated_as_runtime_decision,
        semantic_state_overrides_language_input=semantic_state_overrides_language_input,
        semantic_state_overrides_memory_activation=semantic_state_overrides_memory_activation,
        semantic_state_forces_next_frame=semantic_state_forces_next_frame,
        current_frame_participation_preserved=current_frame_participation_preserved,
        competition_loop_preserved=competition_loop_preserved,
        grounding_ready=grounding_ready,
    )


def build_semantic_state_grounding_guard(
    *,
    frame: PerceptFrame,
    grounding: SemanticStateGrounding,
    source_percept_frame_memory_activation_slice_10_2_ready: bool,
    guard_id: str = "percept_frame_semantic_state_10_3:guard",
) -> SemanticStateGroundingGuard:
    """Guard 10.3 semantic state grounding before slice replacement."""

    semantic_state_slice_readable = bool(
        source_percept_frame_memory_activation_slice_10_2_ready
        and frame.frame_ready
        and grounding.grounding_ready
        and grounding.source_frame_id == frame.frame_id
        and grounding.source_semantic_state_slice_id
    )
    guard_passed = bool(
        semantic_state_slice_readable
        and grounding.payload_ref_only
        and grounding.semantic_state_grounded_as_frame_semantic_context
        and grounding.semantic_state_source_ref_preserved
        and grounding.current_frame_participation_preserved
        and grounding.competition_loop_preserved
        and not grounding.semantic_state_treated_as_external_truth
        and not grounding.semantic_state_treated_as_corpus_read
        and not grounding.semantic_state_treated_as_vector_result
        and not grounding.semantic_state_treated_as_runtime_decision
        and not grounding.semantic_state_overrides_language_input
        and not grounding.semantic_state_overrides_memory_activation
        and not grounding.semantic_state_forces_next_frame
        and not frame.output_readout_started
        and not frame.feedback_controller_started
        and not frame.runtime_decision_finalized
        and not frame.runtime_execution_started
        and not frame.memory_write_performed
        and not frame.output_created
        and not frame.corpus_loaded
        and not frame.vector_connected
        and not frame.frontend_started
    )
    return SemanticStateGroundingGuard(
        guard_id=guard_id,
        source_frame_id=frame.frame_id,
        source_grounding_id=grounding.grounding_id,
        source_percept_frame_memory_activation_slice_10_2_ready=source_percept_frame_memory_activation_slice_10_2_ready,
        semantic_state_slice_readable=semantic_state_slice_readable,
        semantic_state_payload_ref_only=grounding.payload_ref_only,
        semantic_state_grounded_as_frame_semantic_context=grounding.semantic_state_grounded_as_frame_semantic_context,
        semantic_state_source_ref_preserved=grounding.semantic_state_source_ref_preserved,
        current_frame_participation_preserved=grounding.current_frame_participation_preserved,
        competition_loop_preserved=grounding.competition_loop_preserved,
        semantic_state_treated_as_external_truth=grounding.semantic_state_treated_as_external_truth,
        semantic_state_treated_as_corpus_read=grounding.semantic_state_treated_as_corpus_read,
        semantic_state_treated_as_vector_result=grounding.semantic_state_treated_as_vector_result,
        semantic_state_treated_as_runtime_decision=grounding.semantic_state_treated_as_runtime_decision,
        semantic_state_overrides_language_input=grounding.semantic_state_overrides_language_input,
        semantic_state_overrides_memory_activation=grounding.semantic_state_overrides_memory_activation,
        semantic_state_forces_next_frame=grounding.semantic_state_forces_next_frame,
        next_frame_candidate_allowed=False,
        output_readout_allowed=False,
        feedback_controller_allowed=False,
        runtime_decision_finalize_allowed=False,
        runtime_execution_allowed=False,
        memory_write_allowed=False,
        output_intent_allowed=False,
        output_create_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        guard_passed=guard_passed,
    )


def build_grounded_semantic_state_slice(
    *,
    grounding: SemanticStateGrounding,
    guard: SemanticStateGroundingGuard,
    slice_id: str = "percept_frame_semantic_state_10_3:slice:semantic_state_grounded",
) -> GroundedSemanticStateSlice:
    """Build the guarded 10.3 grounded semantic state slice."""

    grounded_slice_ready = bool(
        guard.guard_passed
        and grounding.grounding_ready
        and guard.source_grounding_id == grounding.grounding_id
        and grounding.grounded_payload_ref
        and grounding.semantic_context_ref
        and grounding.payload_ref_only
    )
    return GroundedSemanticStateSlice(
        slice_id=slice_id,
        source_frame_id=grounding.source_frame_id,
        source_grounding_id=grounding.grounding_id,
        source_semantic_state_slice_id=grounding.source_semantic_state_slice_id,
        source_ref=grounding.source_ref,
        slice_kind=SLICE_KIND_SEMANTIC_STATE,
        payload_ref=grounding.grounded_payload_ref if grounded_slice_ready else "",
        semantic_context_ref=grounding.semantic_context_ref if grounded_slice_ready else "",
        grounding_kind=grounding.grounding_kind,
        payload_ref_only=grounding.payload_ref_only,
        participates_in_current_frame=grounding.current_frame_participation_preserved,
        semantic_state_grounded_as_frame_semantic_context=grounding.semantic_state_grounded_as_frame_semantic_context,
        semantic_state_source_ref_preserved=grounding.semantic_state_source_ref_preserved,
        semantic_state_treated_as_external_truth=grounding.semantic_state_treated_as_external_truth,
        semantic_state_treated_as_corpus_read=grounding.semantic_state_treated_as_corpus_read,
        semantic_state_treated_as_vector_result=grounding.semantic_state_treated_as_vector_result,
        semantic_state_treated_as_runtime_decision=grounding.semantic_state_treated_as_runtime_decision,
        semantic_state_overrides_language_input=grounding.semantic_state_overrides_language_input,
        semantic_state_overrides_memory_activation=grounding.semantic_state_overrides_memory_activation,
        semantic_state_forces_next_frame=grounding.semantic_state_forces_next_frame,
        grounded_slice_ready=grounded_slice_ready,
    )


def build_semantic_state_grounding_view(
    *,
    frame: PerceptFrame,
    guard: SemanticStateGroundingGuard,
    grounded_slice: GroundedSemanticStateSlice,
    view_id: str = "percept_frame_semantic_state_10_3:view",
) -> SemanticStateGroundingView:
    """Build 10.3 evidence that semantic state remains context-only."""

    next_frame_candidate_created = False
    output_intent_created = False
    semantic_state_grounding_view_ready = bool(
        guard.guard_passed
        and grounded_slice.grounded_slice_ready
        and guard.source_frame_id == frame.frame_id
        and grounded_slice.source_frame_id == frame.frame_id
        and guard.source_percept_frame_memory_activation_slice_10_2_ready
        and guard.semantic_state_slice_readable
        and grounded_slice.payload_ref_only
        and grounded_slice.semantic_state_grounded_as_frame_semantic_context
        and grounded_slice.semantic_state_source_ref_preserved
        and grounded_slice.participates_in_current_frame
        and guard.competition_loop_preserved
        and not grounded_slice.semantic_state_treated_as_external_truth
        and not grounded_slice.semantic_state_treated_as_corpus_read
        and not grounded_slice.semantic_state_treated_as_vector_result
        and not grounded_slice.semantic_state_treated_as_runtime_decision
        and not grounded_slice.semantic_state_overrides_language_input
        and not grounded_slice.semantic_state_overrides_memory_activation
        and not grounded_slice.semantic_state_forces_next_frame
        and not next_frame_candidate_created
        and not frame.output_readout_started
        and not frame.feedback_controller_started
        and not frame.runtime_decision_finalized
        and not frame.runtime_execution_started
        and not frame.memory_write_performed
        and not output_intent_created
        and not frame.output_created
        and not frame.corpus_loaded
        and not frame.vector_connected
        and not frame.frontend_started
    )
    return SemanticStateGroundingView(
        view_id=view_id,
        source_frame_id=frame.frame_id,
        source_grounding_guard_id=guard.guard_id,
        source_grounded_slice_id=grounded_slice.slice_id,
        source_percept_frame_memory_activation_slice_10_2_ready=guard.source_percept_frame_memory_activation_slice_10_2_ready,
        semantic_state_slice_readable=guard.semantic_state_slice_readable,
        semantic_state_grounded_slice_ready=grounded_slice.grounded_slice_ready,
        semantic_state_grounded_as_frame_semantic_context=grounded_slice.semantic_state_grounded_as_frame_semantic_context,
        semantic_state_payload_ref_only=grounded_slice.payload_ref_only,
        semantic_state_source_ref_preserved=grounded_slice.semantic_state_source_ref_preserved,
        semantic_state_treated_as_external_truth=grounded_slice.semantic_state_treated_as_external_truth,
        semantic_state_treated_as_corpus_read=grounded_slice.semantic_state_treated_as_corpus_read,
        semantic_state_treated_as_vector_result=grounded_slice.semantic_state_treated_as_vector_result,
        semantic_state_treated_as_runtime_decision=grounded_slice.semantic_state_treated_as_runtime_decision,
        semantic_state_overrides_language_input=grounded_slice.semantic_state_overrides_language_input,
        semantic_state_overrides_memory_activation=grounded_slice.semantic_state_overrides_memory_activation,
        semantic_state_forces_next_frame=grounded_slice.semantic_state_forces_next_frame,
        current_frame_participation_preserved=grounded_slice.participates_in_current_frame,
        competition_loop_preserved=guard.competition_loop_preserved,
        next_frame_candidate_created=next_frame_candidate_created,
        output_readout_started=frame.output_readout_started,
        feedback_controller_started=frame.feedback_controller_started,
        runtime_decision_finalized=frame.runtime_decision_finalized,
        runtime_execution_started=frame.runtime_execution_started,
        memory_write_performed=frame.memory_write_performed,
        output_intent_created=output_intent_created,
        output_created=frame.output_created,
        corpus_loaded=frame.corpus_loaded,
        vector_connected=frame.vector_connected,
        frontend_started=frame.frontend_started,
        semantic_state_grounding_view_ready=semantic_state_grounding_view_ready,
    )


def build_runtime_state_grounding(
    *,
    frame: PerceptFrame,
    grounding_id: str = "percept_frame_runtime_state_10_4:grounding",
    grounded_payload_ref: str = "runtime_state:grounded_frame_runtime_candidate_trace",
    runtime_candidate_trace_ref: str = "runtime_candidate_trace:next_decision_candidate_ref",
) -> RuntimeStateGrounding:
    """Ground the 10.0 runtime state slice as a frame-local candidate trace."""

    runtime_state_slice = next(
        (
            frame_slice
            for frame_slice in frame.slices
            if frame_slice.slice_kind == SLICE_KIND_RUNTIME_STATE
        ),
        None,
    )
    runtime_state_slice_readable = bool(
        frame.frame_ready
        and runtime_state_slice is not None
        and runtime_state_slice.slice_ready
        and runtime_state_slice.payload_ref_only
        and runtime_state_slice.participates_in_current_frame
        and runtime_state_slice.source_runtime_trace_id
    )
    runtime_state_source_runtime_trace_preserved = bool(
        runtime_state_slice_readable
        and runtime_state_slice.source_runtime_trace_id == frame.source_runtime_trace_id
    )
    runtime_state_payload_ref_only = bool(
        runtime_state_slice.payload_ref_only if runtime_state_slice else False
    )
    runtime_state_grounded_as_frame_runtime_candidate_trace = bool(
        runtime_state_slice_readable
        and runtime_state_source_runtime_trace_preserved
        and runtime_state_payload_ref_only
        and grounded_payload_ref
        and runtime_candidate_trace_ref
        and RUNTIME_STATE_GROUNDING_KIND_FRAME_RUNTIME_CANDIDATE_TRACE
    )
    runtime_state_treated_as_runtime_decision = False
    runtime_state_treated_as_execution_instruction = False
    runtime_state_treated_as_output_intent = False
    runtime_state_changes_next_decision_candidate = False
    runtime_state_creates_next_frame_candidate = False
    runtime_state_overrides_language_input = False
    runtime_state_overrides_memory_activation = False
    runtime_state_overrides_semantic_state = False
    current_frame_participation_preserved = bool(
        runtime_state_slice_readable
        and not runtime_state_creates_next_frame_candidate
        and not runtime_state_overrides_language_input
        and not runtime_state_overrides_memory_activation
        and not runtime_state_overrides_semantic_state
    )
    competition_loop_preserved = bool(
        current_frame_participation_preserved
        and runtime_state_grounded_as_frame_runtime_candidate_trace
        and not runtime_state_treated_as_runtime_decision
        and not runtime_state_changes_next_decision_candidate
    )
    grounding_ready = bool(
        competition_loop_preserved
        and not runtime_state_treated_as_execution_instruction
        and not runtime_state_treated_as_output_intent
        and not runtime_state_creates_next_frame_candidate
        and not runtime_state_overrides_language_input
        and not runtime_state_overrides_memory_activation
        and not runtime_state_overrides_semantic_state
    )
    return RuntimeStateGrounding(
        grounding_id=grounding_id,
        source_frame_id=frame.frame_id,
        source_runtime_state_slice_id=runtime_state_slice.slice_id if runtime_state_slice else "",
        source_runtime_trace_id=runtime_state_slice.source_runtime_trace_id if runtime_state_slice else "",
        source_payload_ref=runtime_state_slice.payload_ref if runtime_state_slice else "",
        grounded_payload_ref=grounded_payload_ref if grounding_ready else "",
        grounding_kind=RUNTIME_STATE_GROUNDING_KIND_FRAME_RUNTIME_CANDIDATE_TRACE,
        runtime_candidate_trace_ref=runtime_candidate_trace_ref if grounding_ready else "",
        payload_ref_only=runtime_state_payload_ref_only,
        runtime_state_grounded_as_frame_runtime_candidate_trace=runtime_state_grounded_as_frame_runtime_candidate_trace,
        runtime_state_source_runtime_trace_preserved=runtime_state_source_runtime_trace_preserved,
        runtime_state_treated_as_runtime_decision=runtime_state_treated_as_runtime_decision,
        runtime_state_treated_as_execution_instruction=runtime_state_treated_as_execution_instruction,
        runtime_state_treated_as_output_intent=runtime_state_treated_as_output_intent,
        runtime_state_changes_next_decision_candidate=runtime_state_changes_next_decision_candidate,
        runtime_state_creates_next_frame_candidate=runtime_state_creates_next_frame_candidate,
        runtime_state_overrides_language_input=runtime_state_overrides_language_input,
        runtime_state_overrides_memory_activation=runtime_state_overrides_memory_activation,
        runtime_state_overrides_semantic_state=runtime_state_overrides_semantic_state,
        current_frame_participation_preserved=current_frame_participation_preserved,
        competition_loop_preserved=competition_loop_preserved,
        grounding_ready=grounding_ready,
    )


def build_runtime_state_grounding_guard(
    *,
    frame: PerceptFrame,
    grounding: RuntimeStateGrounding,
    source_percept_frame_semantic_state_slice_10_3_ready: bool,
    guard_id: str = "percept_frame_runtime_state_10_4:guard",
) -> RuntimeStateGroundingGuard:
    """Guard 10.4 runtime state grounding before slice replacement."""

    runtime_state_slice_readable = bool(
        source_percept_frame_semantic_state_slice_10_3_ready
        and frame.frame_ready
        and grounding.grounding_ready
        and grounding.source_frame_id == frame.frame_id
        and grounding.source_runtime_state_slice_id
    )
    guard_passed = bool(
        runtime_state_slice_readable
        and grounding.payload_ref_only
        and grounding.runtime_state_grounded_as_frame_runtime_candidate_trace
        and grounding.runtime_state_source_runtime_trace_preserved
        and grounding.current_frame_participation_preserved
        and grounding.competition_loop_preserved
        and not grounding.runtime_state_treated_as_runtime_decision
        and not grounding.runtime_state_treated_as_execution_instruction
        and not grounding.runtime_state_treated_as_output_intent
        and not grounding.runtime_state_changes_next_decision_candidate
        and not grounding.runtime_state_creates_next_frame_candidate
        and not grounding.runtime_state_overrides_language_input
        and not grounding.runtime_state_overrides_memory_activation
        and not grounding.runtime_state_overrides_semantic_state
        and not frame.output_readout_started
        and not frame.feedback_controller_started
        and not frame.runtime_decision_finalized
        and not frame.runtime_execution_started
        and not frame.memory_write_performed
        and not frame.output_created
        and not frame.corpus_loaded
        and not frame.vector_connected
        and not frame.frontend_started
    )
    return RuntimeStateGroundingGuard(
        guard_id=guard_id,
        source_frame_id=frame.frame_id,
        source_grounding_id=grounding.grounding_id,
        source_percept_frame_semantic_state_slice_10_3_ready=source_percept_frame_semantic_state_slice_10_3_ready,
        runtime_state_slice_readable=runtime_state_slice_readable,
        runtime_state_payload_ref_only=grounding.payload_ref_only,
        runtime_state_grounded_as_frame_runtime_candidate_trace=grounding.runtime_state_grounded_as_frame_runtime_candidate_trace,
        runtime_state_source_runtime_trace_preserved=grounding.runtime_state_source_runtime_trace_preserved,
        current_frame_participation_preserved=grounding.current_frame_participation_preserved,
        competition_loop_preserved=grounding.competition_loop_preserved,
        runtime_state_treated_as_runtime_decision=grounding.runtime_state_treated_as_runtime_decision,
        runtime_state_treated_as_execution_instruction=grounding.runtime_state_treated_as_execution_instruction,
        runtime_state_treated_as_output_intent=grounding.runtime_state_treated_as_output_intent,
        runtime_state_changes_next_decision_candidate=grounding.runtime_state_changes_next_decision_candidate,
        runtime_state_creates_next_frame_candidate=grounding.runtime_state_creates_next_frame_candidate,
        runtime_state_overrides_language_input=grounding.runtime_state_overrides_language_input,
        runtime_state_overrides_memory_activation=grounding.runtime_state_overrides_memory_activation,
        runtime_state_overrides_semantic_state=grounding.runtime_state_overrides_semantic_state,
        next_frame_candidate_allowed=False,
        output_readout_allowed=False,
        feedback_controller_allowed=False,
        runtime_decision_finalize_allowed=False,
        runtime_execution_allowed=False,
        memory_write_allowed=False,
        output_intent_allowed=False,
        output_create_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        guard_passed=guard_passed,
    )


def build_grounded_runtime_state_slice(
    *,
    grounding: RuntimeStateGrounding,
    guard: RuntimeStateGroundingGuard,
    slice_id: str = "percept_frame_runtime_state_10_4:slice:runtime_state_grounded",
) -> GroundedRuntimeStateSlice:
    """Build the guarded 10.4 grounded runtime state slice."""

    grounded_slice_ready = bool(
        guard.guard_passed
        and grounding.grounding_ready
        and guard.source_grounding_id == grounding.grounding_id
        and grounding.grounded_payload_ref
        and grounding.runtime_candidate_trace_ref
        and grounding.payload_ref_only
    )
    return GroundedRuntimeStateSlice(
        slice_id=slice_id,
        source_frame_id=grounding.source_frame_id,
        source_grounding_id=grounding.grounding_id,
        source_runtime_state_slice_id=grounding.source_runtime_state_slice_id,
        source_runtime_trace_id=grounding.source_runtime_trace_id,
        slice_kind=SLICE_KIND_RUNTIME_STATE,
        payload_ref=grounding.grounded_payload_ref if grounded_slice_ready else "",
        runtime_candidate_trace_ref=grounding.runtime_candidate_trace_ref if grounded_slice_ready else "",
        grounding_kind=grounding.grounding_kind,
        payload_ref_only=grounding.payload_ref_only,
        participates_in_current_frame=grounding.current_frame_participation_preserved,
        runtime_state_grounded_as_frame_runtime_candidate_trace=grounding.runtime_state_grounded_as_frame_runtime_candidate_trace,
        runtime_state_source_runtime_trace_preserved=grounding.runtime_state_source_runtime_trace_preserved,
        runtime_state_treated_as_runtime_decision=grounding.runtime_state_treated_as_runtime_decision,
        runtime_state_treated_as_execution_instruction=grounding.runtime_state_treated_as_execution_instruction,
        runtime_state_treated_as_output_intent=grounding.runtime_state_treated_as_output_intent,
        runtime_state_changes_next_decision_candidate=grounding.runtime_state_changes_next_decision_candidate,
        runtime_state_creates_next_frame_candidate=grounding.runtime_state_creates_next_frame_candidate,
        runtime_state_overrides_language_input=grounding.runtime_state_overrides_language_input,
        runtime_state_overrides_memory_activation=grounding.runtime_state_overrides_memory_activation,
        runtime_state_overrides_semantic_state=grounding.runtime_state_overrides_semantic_state,
        grounded_slice_ready=grounded_slice_ready,
    )


def build_runtime_state_grounding_view(
    *,
    frame: PerceptFrame,
    guard: RuntimeStateGroundingGuard,
    grounded_slice: GroundedRuntimeStateSlice,
    view_id: str = "percept_frame_runtime_state_10_4:view",
) -> RuntimeStateGroundingView:
    """Build 10.4 evidence that runtime state remains candidate trace only."""

    next_frame_candidate_created = False
    output_intent_created = False
    runtime_state_grounding_view_ready = bool(
        guard.guard_passed
        and grounded_slice.grounded_slice_ready
        and guard.source_frame_id == frame.frame_id
        and grounded_slice.source_frame_id == frame.frame_id
        and guard.source_percept_frame_semantic_state_slice_10_3_ready
        and guard.runtime_state_slice_readable
        and grounded_slice.payload_ref_only
        and grounded_slice.runtime_state_grounded_as_frame_runtime_candidate_trace
        and grounded_slice.runtime_state_source_runtime_trace_preserved
        and grounded_slice.participates_in_current_frame
        and guard.competition_loop_preserved
        and not grounded_slice.runtime_state_treated_as_runtime_decision
        and not grounded_slice.runtime_state_treated_as_execution_instruction
        and not grounded_slice.runtime_state_treated_as_output_intent
        and not grounded_slice.runtime_state_changes_next_decision_candidate
        and not grounded_slice.runtime_state_creates_next_frame_candidate
        and not grounded_slice.runtime_state_overrides_language_input
        and not grounded_slice.runtime_state_overrides_memory_activation
        and not grounded_slice.runtime_state_overrides_semantic_state
        and not next_frame_candidate_created
        and not frame.output_readout_started
        and not frame.feedback_controller_started
        and not frame.runtime_decision_finalized
        and not frame.runtime_execution_started
        and not frame.memory_write_performed
        and not output_intent_created
        and not frame.output_created
        and not frame.corpus_loaded
        and not frame.vector_connected
        and not frame.frontend_started
    )
    return RuntimeStateGroundingView(
        view_id=view_id,
        source_frame_id=frame.frame_id,
        source_grounding_guard_id=guard.guard_id,
        source_grounded_slice_id=grounded_slice.slice_id,
        source_percept_frame_semantic_state_slice_10_3_ready=guard.source_percept_frame_semantic_state_slice_10_3_ready,
        runtime_state_slice_readable=guard.runtime_state_slice_readable,
        runtime_state_grounded_slice_ready=grounded_slice.grounded_slice_ready,
        runtime_state_grounded_as_frame_runtime_candidate_trace=grounded_slice.runtime_state_grounded_as_frame_runtime_candidate_trace,
        runtime_state_payload_ref_only=grounded_slice.payload_ref_only,
        runtime_state_source_runtime_trace_preserved=grounded_slice.runtime_state_source_runtime_trace_preserved,
        runtime_state_treated_as_runtime_decision=grounded_slice.runtime_state_treated_as_runtime_decision,
        runtime_state_treated_as_execution_instruction=grounded_slice.runtime_state_treated_as_execution_instruction,
        runtime_state_treated_as_output_intent=grounded_slice.runtime_state_treated_as_output_intent,
        runtime_state_changes_next_decision_candidate=grounded_slice.runtime_state_changes_next_decision_candidate,
        runtime_state_creates_next_frame_candidate=grounded_slice.runtime_state_creates_next_frame_candidate,
        runtime_state_overrides_language_input=grounded_slice.runtime_state_overrides_language_input,
        runtime_state_overrides_memory_activation=grounded_slice.runtime_state_overrides_memory_activation,
        runtime_state_overrides_semantic_state=grounded_slice.runtime_state_overrides_semantic_state,
        current_frame_participation_preserved=grounded_slice.participates_in_current_frame,
        competition_loop_preserved=guard.competition_loop_preserved,
        next_frame_candidate_created=next_frame_candidate_created,
        output_readout_started=frame.output_readout_started,
        feedback_controller_started=frame.feedback_controller_started,
        runtime_decision_finalized=frame.runtime_decision_finalized,
        runtime_execution_started=frame.runtime_execution_started,
        memory_write_performed=frame.memory_write_performed,
        output_intent_created=output_intent_created,
        output_created=frame.output_created,
        corpus_loaded=frame.corpus_loaded,
        vector_connected=frame.vector_connected,
        frontend_started=frame.frontend_started,
        runtime_state_grounding_view_ready=runtime_state_grounding_view_ready,
    )


def build_output_residue_grounding(
    *,
    frame: PerceptFrame,
    grounding_id: str = "percept_frame_output_residue_10_5:grounding",
    grounded_payload_ref: str = "output_residue:grounded_empty_frame_residue",
    empty_residue_ref: str = "output_residue_empty:before_output_readout",
) -> OutputResidueGrounding:
    """Ground the 10.0 output residue slice as an empty output boundary."""

    output_residue_slice = next(
        (
            frame_slice
            for frame_slice in frame.slices
            if frame_slice.slice_kind == SLICE_KIND_OUTPUT_RESIDUE
        ),
        None,
    )
    output_residue_slice_readable = bool(
        frame.frame_ready
        and output_residue_slice is not None
        and output_residue_slice.slice_ready
        and output_residue_slice.payload_ref_only
        and output_residue_slice.participates_in_current_frame
    )
    output_residue_source_ref_preserved = bool(
        output_residue_slice_readable
        and output_residue_slice.source_ref
    )
    output_residue_payload_ref_only = bool(
        output_residue_slice.payload_ref_only if output_residue_slice else False
    )
    output_residue_grounded_as_empty_frame_residue = bool(
        output_residue_slice_readable
        and output_residue_source_ref_preserved
        and output_residue_payload_ref_only
        and grounded_payload_ref
        and empty_residue_ref
        and OUTPUT_RESIDUE_GROUNDING_KIND_EMPTY_FRAME_RESIDUE
    )
    output_residue_treated_as_output_readout = False
    output_residue_treated_as_shadow_readout = False
    output_residue_treated_as_output_intent = False
    output_residue_treated_as_real_output = False
    output_residue_requests_output = False
    output_residue_consumes_runtime_candidate = False
    output_residue_opens_feedback = False
    output_residue_marks_no_prior_output = bool(
        output_residue_grounded_as_empty_frame_residue
        and not frame.output_readout_started
        and not frame.output_created
    )
    current_frame_participation_preserved = bool(
        output_residue_slice_readable
        and not output_residue_requests_output
        and not output_residue_consumes_runtime_candidate
        and not output_residue_opens_feedback
    )
    competition_loop_preserved = bool(
        current_frame_participation_preserved
        and output_residue_marks_no_prior_output
        and not output_residue_treated_as_output_readout
        and not output_residue_treated_as_shadow_readout
    )
    grounding_ready = bool(
        competition_loop_preserved
        and not output_residue_treated_as_output_intent
        and not output_residue_treated_as_real_output
        and not output_residue_requests_output
        and not output_residue_consumes_runtime_candidate
        and not output_residue_opens_feedback
    )
    return OutputResidueGrounding(
        grounding_id=grounding_id,
        source_frame_id=frame.frame_id,
        source_output_residue_slice_id=output_residue_slice.slice_id if output_residue_slice else "",
        source_ref=output_residue_slice.source_ref if output_residue_slice else "",
        source_payload_ref=output_residue_slice.payload_ref if output_residue_slice else "",
        grounded_payload_ref=grounded_payload_ref if grounding_ready else "",
        grounding_kind=OUTPUT_RESIDUE_GROUNDING_KIND_EMPTY_FRAME_RESIDUE,
        empty_residue_ref=empty_residue_ref if grounding_ready else "",
        payload_ref_only=output_residue_payload_ref_only,
        output_residue_grounded_as_empty_frame_residue=output_residue_grounded_as_empty_frame_residue,
        output_residue_source_ref_preserved=output_residue_source_ref_preserved,
        output_residue_marks_no_prior_output=output_residue_marks_no_prior_output,
        output_residue_treated_as_output_readout=output_residue_treated_as_output_readout,
        output_residue_treated_as_shadow_readout=output_residue_treated_as_shadow_readout,
        output_residue_treated_as_output_intent=output_residue_treated_as_output_intent,
        output_residue_treated_as_real_output=output_residue_treated_as_real_output,
        output_residue_requests_output=output_residue_requests_output,
        output_residue_consumes_runtime_candidate=output_residue_consumes_runtime_candidate,
        output_residue_opens_feedback=output_residue_opens_feedback,
        current_frame_participation_preserved=current_frame_participation_preserved,
        competition_loop_preserved=competition_loop_preserved,
        grounding_ready=grounding_ready,
    )


def build_output_residue_grounding_guard(
    *,
    frame: PerceptFrame,
    grounding: OutputResidueGrounding,
    source_percept_frame_runtime_state_slice_10_4_ready: bool,
    guard_id: str = "percept_frame_output_residue_10_5:guard",
) -> OutputResidueGroundingGuard:
    """Guard 10.5 output residue grounding before slice replacement."""

    output_residue_slice_readable = bool(
        source_percept_frame_runtime_state_slice_10_4_ready
        and frame.frame_ready
        and grounding.grounding_ready
        and grounding.source_frame_id == frame.frame_id
        and grounding.source_output_residue_slice_id
    )
    guard_passed = bool(
        output_residue_slice_readable
        and grounding.payload_ref_only
        and grounding.output_residue_grounded_as_empty_frame_residue
        and grounding.output_residue_source_ref_preserved
        and grounding.output_residue_marks_no_prior_output
        and grounding.current_frame_participation_preserved
        and grounding.competition_loop_preserved
        and not grounding.output_residue_treated_as_output_readout
        and not grounding.output_residue_treated_as_shadow_readout
        and not grounding.output_residue_treated_as_output_intent
        and not grounding.output_residue_treated_as_real_output
        and not grounding.output_residue_requests_output
        and not grounding.output_residue_consumes_runtime_candidate
        and not grounding.output_residue_opens_feedback
        and not frame.output_readout_started
        and not frame.feedback_controller_started
        and not frame.runtime_decision_finalized
        and not frame.runtime_execution_started
        and not frame.memory_write_performed
        and not frame.output_created
        and not frame.corpus_loaded
        and not frame.vector_connected
        and not frame.frontend_started
    )
    return OutputResidueGroundingGuard(
        guard_id=guard_id,
        source_frame_id=frame.frame_id,
        source_grounding_id=grounding.grounding_id,
        source_percept_frame_runtime_state_slice_10_4_ready=source_percept_frame_runtime_state_slice_10_4_ready,
        output_residue_slice_readable=output_residue_slice_readable,
        output_residue_payload_ref_only=grounding.payload_ref_only,
        output_residue_grounded_as_empty_frame_residue=grounding.output_residue_grounded_as_empty_frame_residue,
        output_residue_source_ref_preserved=grounding.output_residue_source_ref_preserved,
        output_residue_marks_no_prior_output=grounding.output_residue_marks_no_prior_output,
        current_frame_participation_preserved=grounding.current_frame_participation_preserved,
        competition_loop_preserved=grounding.competition_loop_preserved,
        output_residue_treated_as_output_readout=grounding.output_residue_treated_as_output_readout,
        output_residue_treated_as_shadow_readout=grounding.output_residue_treated_as_shadow_readout,
        output_residue_treated_as_output_intent=grounding.output_residue_treated_as_output_intent,
        output_residue_treated_as_real_output=grounding.output_residue_treated_as_real_output,
        output_residue_requests_output=grounding.output_residue_requests_output,
        output_residue_consumes_runtime_candidate=grounding.output_residue_consumes_runtime_candidate,
        output_residue_opens_feedback=grounding.output_residue_opens_feedback,
        next_frame_candidate_allowed=False,
        output_readout_allowed=False,
        shadow_readout_allowed=False,
        feedback_controller_allowed=False,
        runtime_decision_finalize_allowed=False,
        runtime_execution_allowed=False,
        memory_write_allowed=False,
        output_intent_allowed=False,
        output_create_allowed=False,
        corpus_load_allowed=False,
        vector_connect_allowed=False,
        frontend_start_allowed=False,
        guard_passed=guard_passed,
    )


def build_grounded_output_residue_slice(
    *,
    grounding: OutputResidueGrounding,
    guard: OutputResidueGroundingGuard,
    slice_id: str = "percept_frame_output_residue_10_5:slice:output_residue_grounded",
) -> GroundedOutputResidueSlice:
    """Build the guarded 10.5 grounded output residue slice."""

    grounded_slice_ready = bool(
        guard.guard_passed
        and grounding.grounding_ready
        and guard.source_grounding_id == grounding.grounding_id
        and grounding.grounded_payload_ref
        and grounding.empty_residue_ref
        and grounding.payload_ref_only
    )
    return GroundedOutputResidueSlice(
        slice_id=slice_id,
        source_frame_id=grounding.source_frame_id,
        source_grounding_id=grounding.grounding_id,
        source_output_residue_slice_id=grounding.source_output_residue_slice_id,
        source_ref=grounding.source_ref,
        slice_kind=SLICE_KIND_OUTPUT_RESIDUE,
        payload_ref=grounding.grounded_payload_ref if grounded_slice_ready else "",
        empty_residue_ref=grounding.empty_residue_ref if grounded_slice_ready else "",
        grounding_kind=grounding.grounding_kind,
        payload_ref_only=grounding.payload_ref_only,
        participates_in_current_frame=grounding.current_frame_participation_preserved,
        output_residue_grounded_as_empty_frame_residue=grounding.output_residue_grounded_as_empty_frame_residue,
        output_residue_source_ref_preserved=grounding.output_residue_source_ref_preserved,
        output_residue_marks_no_prior_output=grounding.output_residue_marks_no_prior_output,
        output_residue_treated_as_output_readout=grounding.output_residue_treated_as_output_readout,
        output_residue_treated_as_shadow_readout=grounding.output_residue_treated_as_shadow_readout,
        output_residue_treated_as_output_intent=grounding.output_residue_treated_as_output_intent,
        output_residue_treated_as_real_output=grounding.output_residue_treated_as_real_output,
        output_residue_requests_output=grounding.output_residue_requests_output,
        output_residue_consumes_runtime_candidate=grounding.output_residue_consumes_runtime_candidate,
        output_residue_opens_feedback=grounding.output_residue_opens_feedback,
        grounded_slice_ready=grounded_slice_ready,
    )


def build_output_residue_grounding_view(
    *,
    frame: PerceptFrame,
    guard: OutputResidueGroundingGuard,
    grounded_slice: GroundedOutputResidueSlice,
    view_id: str = "percept_frame_output_residue_10_5:view",
) -> OutputResidueGroundingView:
    """Build 10.5 evidence that output residue remains empty boundary only."""

    next_frame_candidate_created = False
    shadow_readout_started = False
    output_intent_created = False
    output_residue_grounding_view_ready = bool(
        guard.guard_passed
        and grounded_slice.grounded_slice_ready
        and guard.source_frame_id == frame.frame_id
        and grounded_slice.source_frame_id == frame.frame_id
        and guard.source_percept_frame_runtime_state_slice_10_4_ready
        and guard.output_residue_slice_readable
        and grounded_slice.payload_ref_only
        and grounded_slice.output_residue_grounded_as_empty_frame_residue
        and grounded_slice.output_residue_source_ref_preserved
        and grounded_slice.output_residue_marks_no_prior_output
        and grounded_slice.participates_in_current_frame
        and guard.competition_loop_preserved
        and not grounded_slice.output_residue_treated_as_output_readout
        and not grounded_slice.output_residue_treated_as_shadow_readout
        and not grounded_slice.output_residue_treated_as_output_intent
        and not grounded_slice.output_residue_treated_as_real_output
        and not grounded_slice.output_residue_requests_output
        and not grounded_slice.output_residue_consumes_runtime_candidate
        and not grounded_slice.output_residue_opens_feedback
        and not next_frame_candidate_created
        and not frame.output_readout_started
        and not shadow_readout_started
        and not frame.feedback_controller_started
        and not frame.runtime_decision_finalized
        and not frame.runtime_execution_started
        and not frame.memory_write_performed
        and not output_intent_created
        and not frame.output_created
        and not frame.corpus_loaded
        and not frame.vector_connected
        and not frame.frontend_started
    )
    return OutputResidueGroundingView(
        view_id=view_id,
        source_frame_id=frame.frame_id,
        source_grounding_guard_id=guard.guard_id,
        source_grounded_slice_id=grounded_slice.slice_id,
        source_percept_frame_runtime_state_slice_10_4_ready=guard.source_percept_frame_runtime_state_slice_10_4_ready,
        output_residue_slice_readable=guard.output_residue_slice_readable,
        output_residue_grounded_slice_ready=grounded_slice.grounded_slice_ready,
        output_residue_grounded_as_empty_frame_residue=grounded_slice.output_residue_grounded_as_empty_frame_residue,
        output_residue_payload_ref_only=grounded_slice.payload_ref_only,
        output_residue_source_ref_preserved=grounded_slice.output_residue_source_ref_preserved,
        output_residue_marks_no_prior_output=grounded_slice.output_residue_marks_no_prior_output,
        output_residue_treated_as_output_readout=grounded_slice.output_residue_treated_as_output_readout,
        output_residue_treated_as_shadow_readout=grounded_slice.output_residue_treated_as_shadow_readout,
        output_residue_treated_as_output_intent=grounded_slice.output_residue_treated_as_output_intent,
        output_residue_treated_as_real_output=grounded_slice.output_residue_treated_as_real_output,
        output_residue_requests_output=grounded_slice.output_residue_requests_output,
        output_residue_consumes_runtime_candidate=grounded_slice.output_residue_consumes_runtime_candidate,
        output_residue_opens_feedback=grounded_slice.output_residue_opens_feedback,
        current_frame_participation_preserved=grounded_slice.participates_in_current_frame,
        competition_loop_preserved=guard.competition_loop_preserved,
        next_frame_candidate_created=next_frame_candidate_created,
        output_readout_started=frame.output_readout_started,
        shadow_readout_started=shadow_readout_started,
        feedback_controller_started=frame.feedback_controller_started,
        runtime_decision_finalized=frame.runtime_decision_finalized,
        runtime_execution_started=frame.runtime_execution_started,
        memory_write_performed=frame.memory_write_performed,
        output_intent_created=output_intent_created,
        output_created=frame.output_created,
        corpus_loaded=frame.corpus_loaded,
        vector_connected=frame.vector_connected,
        frontend_started=frame.frontend_started,
        output_residue_grounding_view_ready=output_residue_grounding_view_ready,
    )


__all__ = [
    "LANGUAGE_INPUT_GROUNDING_KIND_CURRENT_FRAME_DIFFERENCE",
    "MEMORY_ACTIVATION_GROUNDING_KIND_FRAME_HISTORY_TRACE",
    "OUTPUT_RESIDUE_GROUNDING_KIND_EMPTY_FRAME_RESIDUE",
    "RUNTIME_STATE_GROUNDING_KIND_FRAME_RUNTIME_CANDIDATE_TRACE",
    "SEMANTIC_STATE_GROUNDING_KIND_FRAME_SEMANTIC_CONTEXT",
    "PERCEPT_FRAME_10_0_SOURCE_VERSION",
    "PERCEPT_FRAME_10_0_VERSION",
    "PERCEPT_FRAME_LANGUAGE_INPUT_10_1_SOURCE_VERSION",
    "PERCEPT_FRAME_LANGUAGE_INPUT_10_1_VERSION",
    "PERCEPT_FRAME_MEMORY_ACTIVATION_10_2_SOURCE_VERSION",
    "PERCEPT_FRAME_MEMORY_ACTIVATION_10_2_VERSION",
    "PERCEPT_FRAME_OUTPUT_RESIDUE_10_5_SOURCE_VERSION",
    "PERCEPT_FRAME_OUTPUT_RESIDUE_10_5_VERSION",
    "PERCEPT_FRAME_RUNTIME_STATE_10_4_SOURCE_VERSION",
    "PERCEPT_FRAME_RUNTIME_STATE_10_4_VERSION",
    "PERCEPT_FRAME_SEMANTIC_STATE_10_3_SOURCE_VERSION",
    "PERCEPT_FRAME_SEMANTIC_STATE_10_3_VERSION",
    "REQUIRED_PERCEPT_FRAME_10_0_SLICE_KINDS",
    "SLICE_KIND_LANGUAGE_INPUT",
    "SLICE_KIND_MEMORY_ACTIVATION",
    "SLICE_KIND_OUTPUT_RESIDUE",
    "SLICE_KIND_RUNTIME_STATE",
    "SLICE_KIND_SEMANTIC_STATE",
    "GroundedLanguageInputSlice",
    "GroundedMemoryActivationSlice",
    "GroundedOutputResidueSlice",
    "GroundedRuntimeStateSlice",
    "GroundedSemanticStateSlice",
    "LanguageInputGrounding",
    "LanguageInputGroundingGuard",
    "LanguageInputGroundingView",
    "MemoryActivationGrounding",
    "MemoryActivationGroundingGuard",
    "MemoryActivationGroundingView",
    "OutputResidueGrounding",
    "OutputResidueGroundingGuard",
    "OutputResidueGroundingView",
    "PerceptFrame",
    "PerceptFrameGuard",
    "PerceptFrameSlice",
    "PerceptFrameView",
    "RuntimeStateGrounding",
    "RuntimeStateGroundingGuard",
    "RuntimeStateGroundingView",
    "SemanticStateGrounding",
    "SemanticStateGroundingGuard",
    "SemanticStateGroundingView",
    "build_grounded_language_input_slice",
    "build_grounded_memory_activation_slice",
    "build_grounded_output_residue_slice",
    "build_grounded_runtime_state_slice",
    "build_grounded_semantic_state_slice",
    "build_language_input_slice",
    "build_language_input_grounding",
    "build_language_input_grounding_guard",
    "build_language_input_grounding_view",
    "build_memory_activation_grounding",
    "build_memory_activation_grounding_guard",
    "build_memory_activation_grounding_view",
    "build_memory_activation_slice",
    "build_output_residue_grounding",
    "build_output_residue_grounding_guard",
    "build_output_residue_grounding_view",
    "build_output_residue_slice",
    "build_percept_frame",
    "build_percept_frame_guard",
    "build_percept_frame_slice",
    "build_percept_frame_view",
    "build_runtime_state_slice",
    "build_runtime_state_grounding",
    "build_runtime_state_grounding_guard",
    "build_runtime_state_grounding_view",
    "build_semantic_state_slice",
    "build_semantic_state_grounding",
    "build_semantic_state_grounding_guard",
    "build_semantic_state_grounding_view",
]
