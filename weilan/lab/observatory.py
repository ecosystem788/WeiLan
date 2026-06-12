"""Static HTML observatory for one full 20.8 corpus run.

The observatory is a lab-side window, not a verifier. It reads the existing
corpus and lab harnesses, then writes a single self-contained UTF-8 HTML file
at the repository root. No result from this module enters ``run_all``.

Run:

    python -m weilan.lab.observatory
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Dict, Iterable, Optional, Tuple

from weilan.lab.arbitration_m2_check import (
    CAP_GRID,
    cap_star,
    declared_verdict,
    run_exam,
)
from weilan.lab.deposition_m3a_check import build_records
from weilan.lab.eval_20_8d import EvalRun, load_items, run_leave_one_out
from weilan.lab.generalization_m1_check import (
    decide_m1,
    load_corpus_texts,
    load_probe,
    run_condition,
)
from weilan.lab.overmerge_audit_20_8f import (
    OvermergeAuditReport,
    run_overmerge_audit,
)
from weilan.lab.recall_m3d_check import (
    build_full_world,
    flatten_members,
)
from weilan.lab.type_clusters_m3c_check import (
    AVG_LINK_THRESHOLD,
    MONOSEMY_CONTROLS,
    POLYSEMY_SURFACE,
    build_world,
)
from weilan.language_ingress.distribution_profile import (
    WordDistributionProfile,
    build_profiles,
)
from weilan.language_ingress.embedding_provider import default_provider
from weilan.language_ingress.tokenizer import tokenize
from weilan.memory.deposition import DepositionRecord, LineageEntry
from weilan.memory.type_clusters import TypeClusterRecord
from weilan.memory.working_frame import RecallAssignment, WorkingFrame, build_working_frame
from weilan.semantic_competition.recurrence import ContentKey
from weilan.semantic_competition.slot_competition import (
    CorpusCompetitionRun,
    SlotCompetitionResult,
    StepRecord,
    run_corpus_competitions,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_PATH = REPO_ROOT / "observatory.html"


@dataclass(frozen=True)
class ObservatoryData:
    """All material needed by the static report renderer."""

    run: CorpusCompetitionRun
    loo: EvalRun
    audit: OvermergeAuditReport
    tokens: Tuple[Tuple[str, ...], ...]
    profiles: Tuple[WordDistributionProfile, ...]
    recurrence_rows: Tuple[Tuple[ContentKey, int], ...]
    m1: "M1ObservatoryData"
    m2: "M2ObservatoryData"
    m3: "M3ObservatoryData"
    m3d: "M3dObservatoryData"


@dataclass(frozen=True)
class M1ObservatoryData:
    """M1 generalization exam data, sourced from the existing check module."""

    strict: Dict[str, object]
    few_shot: Dict[str, object]
    verdict: str


@dataclass(frozen=True)
class M2ToxicVoteRow:
    """One candidate's vote value in the selected toxic role slot."""

    role_type: str
    source_term: str
    target_term: str
    negated: bool
    vote: float


@dataclass(frozen=True)
class M2ObservatoryData:
    """M2 arbitration exam data, sourced from the existing check module."""

    results: Dict[float, Dict[str, object]]
    cap_b: float
    cap_c: float
    verdict: str
    toxic_item_id: str
    toxic_text: str
    toxic_cap: float
    toxic_slot_key: str
    toxic_votes: Tuple[M2ToxicVoteRow, ...]


@dataclass(frozen=True)
class M3TypeClusterView:
    """Rendered view of one type cluster without annotation labels."""

    record: TypeClusterRecord
    member_texts: Tuple[str, ...]


@dataclass(frozen=True)
class M3ObservatoryData:
    """M3 deposition and type data, sourced from existing M3 check modules."""

    record_count: int
    top_records: Tuple[DepositionRecord, ...]
    lineage_record: Optional[DepositionRecord]
    lineage_entries: Tuple[LineageEntry, ...]
    apple_clusters: Tuple[M3TypeClusterView, ...]
    monosemy_counts: Dict[str, int]


@dataclass(frozen=True)
class M3dFrameRow:
    """One co-presence row in the M3d working frame example."""

    surface: str
    context: str
    type_id: str
    member_count: str
    assignment: RecallAssignment


@dataclass(frozen=True)
class M3dObservatoryData:
    """M3d recall frame example, sourced from the existing verifier path."""

    probe_text: str
    frame: WorkingFrame
    rows: Tuple[M3dFrameRow, ...]


def _fmt_float(value: float) -> str:
    return f"{value:.3f}"


def _status_class(ok: bool) -> str:
    return "ok" if ok else "bad"


def _html_join(parts: Iterable[str]) -> str:
    return "\n".join(parts)


def _cell(value: object, class_name: str = "") -> str:
    attr = f' class="{class_name}"' if class_name else ""
    return f"<td{attr}>{escape(str(value))}</td>"


def _bool_class(value: bool) -> str:
    return "ok" if value else "bad"


def _winner_tuple_label(winner: Tuple[str, str, str, bool]) -> str:
    role_type, source_term, target_term, negated = winner
    return f"{role_type}: {source_term} -> {target_term} / negated={negated}"


def _candidate_label(result: SlotCompetitionResult) -> str:
    winner = next(
        c for c in result.candidates if c.candidate_id == result.final_winner_id
    )
    return (
        f"{winner.role_type}: {winner.source_term} -> {winner.target_term}"
        f" / negated={winner.negated}"
    )


def _collect_m1_data() -> M1ObservatoryData:
    probe_items = load_probe()
    corpus_texts = load_corpus_texts()
    strict = run_condition("strict", probe_items, corpus_texts)
    few_shot = run_condition("few_shot", probe_items, corpus_texts)
    profile_total = few_shot["profile_total"]
    profile_accuracy = (
        few_shot["profile_correct"] / profile_total if profile_total else 0.0
    )
    verdict = decide_m1(strict["marker_accuracy"], profile_accuracy)
    return M1ObservatoryData(strict=strict, few_shot=few_shot, verdict=verdict)


def _toxic_vote_rows(
    *,
    items,
    vote_records,
    baseline: CorpusCompetitionRun,
) -> Tuple[str, str, float, str, Tuple[M2ToxicVoteRow, ...]]:
    target_index = next(
        index
        for index, item in enumerate(items)
        if item.item_id == "role_human_dog_001"
    )
    positive_caps = tuple(cap for cap in CAP_GRID if cap > 0.0)
    toxic_cap = positive_caps[0] if positive_caps else 0.0
    votes = next(
        record_votes
        for cap, index, record_votes in vote_records
        if cap == toxic_cap and index == target_index
    )
    slots: Dict[str, list] = {}
    for candidate in baseline.sentences[target_index].candidates:
        slots.setdefault(candidate.slot_key, []).append(candidate)
    toxic_slot_key = next(
        slot_key
        for slot_key, members in sorted(slots.items())
        if slot_key.startswith("agent:")
        and any(candidate.source_term == "人" for candidate in members)
    )
    rows = tuple(
        M2ToxicVoteRow(
            role_type=candidate.role_type,
            source_term=candidate.source_term,
            target_term=candidate.target_term,
            negated=candidate.negated,
            vote=votes.get(candidate.candidate_id, 0.0),
        )
        for candidate in slots[toxic_slot_key]
    )
    item = items[target_index]
    return item.item_id, item.text, toxic_cap, toxic_slot_key, rows


def _collect_m2_data() -> M2ObservatoryData:
    items, results, vote_records, baseline = run_exam()
    cap_b = cap_star(results, "B")
    cap_c = cap_star(results, "C")
    toxic_item_id, toxic_text, toxic_cap, toxic_slot_key, toxic_votes = _toxic_vote_rows(
        items=items,
        vote_records=vote_records,
        baseline=baseline,
    )
    return M2ObservatoryData(
        results=results,
        cap_b=cap_b,
        cap_c=cap_c,
        verdict=declared_verdict(cap_b, cap_c),
        toxic_item_id=toxic_item_id,
        toxic_text=toxic_text,
        toxic_cap=toxic_cap,
        toxic_slot_key=toxic_slot_key,
        toxic_votes=toxic_votes,
    )


def _collect_m3_data() -> M3ObservatoryData:
    _, _, records = build_records()
    top_records = tuple(
        sorted(
            records.values(),
            key=lambda record: (record.strength, record.win_count, record.record_id),
            reverse=True,
        )[:15]
    )
    lineage_record = next(
        (
            record
            for record in top_records
            if record.win_count >= 2
        ),
        next(
            (
                record
                for record in sorted(
                    records.values(),
                    key=lambda r: (r.win_count, r.strength, r.record_id),
                    reverse=True,
                )
                if record.win_count >= 2
            ),
            None,
        ),
    )
    lineage_entries = lineage_record.lineage if lineage_record is not None else ()

    _, type_records, _, by_surface, _ = build_world(AVG_LINK_THRESHOLD)
    occurrences = {
        occurrence.occurrence_ref: occurrence
        for members in by_surface.values()
        for occurrence in members
    }
    apple_clusters = tuple(
        M3TypeClusterView(
            record=record,
            member_texts=tuple(
                occurrences[ref].sentence_text
                for ref in record.member_refs
                if ref in occurrences
            ),
        )
        for record in type_records
        if record.surface == POLYSEMY_SURFACE
    )
    monosemy_counts = {
        surface: sum(1 for record in type_records if record.surface == surface)
        for surface in MONOSEMY_CONTROLS
    }
    return M3ObservatoryData(
        record_count=len(records),
        top_records=top_records,
        lineage_record=lineage_record,
        lineage_entries=lineage_entries,
        apple_clusters=apple_clusters,
        monosemy_counts=monosemy_counts,
    )


def _collect_m3d_data() -> M3dObservatoryData:
    provider = default_provider()
    payload, records, _, by_surface, deposition = build_full_world(provider)
    members = flatten_members(by_surface)
    probe_text = next(
        row["text"]
        for row in payload["items"]
        if row["validation_group"] == "polysemy_split"
    )
    frame = build_working_frame(
        probe_text, "probe", records, members, deposition, provider
    )
    types_by_id = {record.type_id: record for record in frame.recalled_types}
    assignments_by_ref = {
        assignment.occurrence_ref: assignment for assignment in frame.assignments
    }
    rows = []
    for occurrence in frame.occurrences:
        assignment = assignments_by_ref[occurrence.occurrence_ref]
        type_record = types_by_id.get(assignment.type_id or "")
        rows.append(
            M3dFrameRow(
                surface=occurrence.surface,
                context=" / ".join(occurrence.context_tokens),
                type_id=type_record.type_id if type_record is not None else "",
                member_count=(
                    str(type_record.member_count)
                    if type_record is not None
                    else ""
                ),
                assignment=assignment,
            )
        )
    return M3dObservatoryData(
        probe_text=probe_text,
        frame=frame,
        rows=tuple(rows),
    )


def collect_data() -> ObservatoryData:
    """Run the existing corpus, evaluation, audit, profile and recurrence paths."""

    items = load_items()
    texts = tuple(item.text for item in items)
    run = run_corpus_competitions(texts)
    loo = run_leave_one_out(items)
    audit = run_overmerge_audit(items)
    tokens = tuple(tuple(token.text for token in tokenize(text)) for text in texts)
    profiles_by_word = build_profiles(tokens)
    profiles = tuple(
        sorted(
            (
                profile
                for profile in profiles_by_word.values()
                if (
                    profile.after_predicative_count
                    or profile.after_nominal_intro_count
                )
            ),
            key=lambda p: (
                p.property_score,
                p.entity_score,
                p.occurrence_count,
                p.word,
            ),
            reverse=True,
        )
    )
    recurrence_rows = tuple(
        sorted(
            run.recurrence_table.items(),
            key=lambda row: (row[1], row[0]),
            reverse=True,
        )
    )
    return ObservatoryData(
        run=run,
        loo=loo,
        audit=audit,
        tokens=tokens,
        profiles=profiles,
        recurrence_rows=recurrence_rows,
        m1=_collect_m1_data(),
        m2=_collect_m2_data(),
        m3=_collect_m3_data(),
        m3d=_collect_m3d_data(),
    )


def render_overview(data: ObservatoryData) -> str:
    rows = []
    for sentence in data.run.sentences:
        token_text = " / ".join(data.tokens[sentence.sentence_index])
        if sentence.slot_results:
            winner_lines = []
            for result in sentence.slot_results:
                defer_mark = (
                    ' <span class="pill defer">defer</span>'
                    if result.deferred
                    else ""
                )
                winner_lines.append(
                    f"<li><code>{escape(result.slot_key)}</code>: "
                    f"{escape(_candidate_label(result))}"
                    f" <span class=\"muted\">"
                    f"{_fmt_float(result.margin_initial)} -> "
                    f"{_fmt_float(result.margin_final)}</span>"
                    f"{defer_mark}</li>"
                )
            winners = "<ul>" + _html_join(winner_lines) + "</ul>"
        else:
            winners = '<span class="muted">no scored slots</span>'
        rows.append(
            "<tr>"
            + _cell(f"s{sentence.sentence_index:02d}")
            + _cell(sentence.text)
            + _cell(token_text)
            + f"<td>{winners}</td>"
            + "</tr>"
        )
    return (
        "<section>"
        "<h2>1. 逐句总览</h2>"
        "<table>"
        "<thead><tr><th>句</th><th>原句</th><th>分词</th>"
        "<th>槽胜者 / margin 初值 -> 终值 / defer</th></tr></thead>"
        f"<tbody>{_html_join(rows)}</tbody>"
        "</table>"
        "</section>"
    )


def _render_step_table(step: StepRecord) -> str:
    q_rows = _html_join(
        "<tr>" + _cell(candidate_id) + _cell(_fmt_float(q_value), "num") + "</tr>"
        for candidate_id, q_value in step.q_map
    )
    breakdown_rows = []
    for candidate_id, breakdown in step.breakdowns:
        breakdown_rows.append(
            "<tr>"
            + _cell(candidate_id)
            + _cell(_fmt_float(breakdown.q_advantage), "num")
            + _cell(_fmt_float(breakdown.structural_support), "num")
            + _cell(_fmt_float(breakdown.recurrence_support), "num")
            + _cell(_fmt_float(breakdown.field_match), "num")
            + _cell(_fmt_float(breakdown.pressure_penalty), "num")
            + _cell(_fmt_float(breakdown.total_advantage), "num")
            + "</tr>"
        )
    return (
        f"<h4>step {step.step_index} / {escape(step.stage)}"
        f" / q_conserved={step.q_conserved}</h4>"
        "<div class=\"two-col\">"
        "<table><thead><tr><th>candidate</th><th>q</th></tr></thead>"
        f"<tbody>{q_rows}</tbody></table>"
        "<table><thead><tr><th>candidate</th><th>q_adv</th>"
        "<th>struct</th><th>recur</th><th>field</th><th>pressure</th>"
        "<th>total</th></tr></thead>"
        f"<tbody>{_html_join(breakdown_rows)}</tbody></table>"
        "</div>"
    )


def render_competition_details(data: ObservatoryData) -> str:
    blocks = []
    for sentence in data.run.sentences:
        if not sentence.slot_results:
            continue
        slot_blocks = []
        for result in sentence.slot_results:
            attribution = ", ".join(
                f"{name}={_fmt_float(value)}" for name, value in result.attribution
            )
            step_tables = _html_join(_render_step_table(step) for step in result.steps)
            slot_blocks.append(
                "<details>"
                f"<summary><code>{escape(result.slot_key)}</code> -> "
                f"{escape(_candidate_label(result))}"
                f" ({_fmt_float(result.margin_initial)} -> "
                f"{_fmt_float(result.margin_final)})"
                f"{' defer' if result.deferred else ''}</summary>"
                f"<p class=\"muted\">attribution: {escape(attribution)}</p>"
                f"{step_tables}"
                "</details>"
            )
        blocks.append(
            "<details>"
            f"<summary>s{sentence.sentence_index:02d} "
            f"{escape(sentence.text)}</summary>"
            f"{_html_join(slot_blocks)}"
            "</details>"
        )
    return (
        "<section>"
        "<h2>2. 槽竞争详情</h2>"
        f"{_html_join(blocks)}"
        "</section>"
    )


def render_profiles_and_recurrence(data: ObservatoryData) -> str:
    profile_rows = []
    for profile in data.profiles:
        profile_rows.append(
            "<tr>"
            + _cell(profile.word)
            + _cell(profile.occurrence_count, "num")
            + _cell(profile.after_predicative_count, "num")
            + _cell(profile.after_nominal_intro_count, "num")
            + _cell(_fmt_float(profile.property_score), "num")
            + _cell(_fmt_float(profile.entity_score), "num")
            + "</tr>"
        )
    recurrence_rows = []
    for key, count in data.recurrence_rows:
        role_type, source_term, target_term, negated = key
        recurrence_rows.append(
            "<tr>"
            + _cell(role_type)
            + _cell(source_term)
            + _cell(target_term)
            + _cell(str(negated))
            + _cell(count, "num")
            + "</tr>"
        )
    return (
        "<section>"
        "<h2>3. 画像表与复现表</h2>"
        "<div class=\"two-col\">"
        "<div><h3>画像表</h3><table>"
        "<thead><tr><th>词</th><th>出现</th><th>property 接触</th>"
        "<th>entity 接触</th><th>property</th><th>entity</th></tr></thead>"
        f"<tbody>{_html_join(profile_rows)}</tbody></table></div>"
        "<div><h3>复现表</h3><table>"
        "<thead><tr><th>role</th><th>source</th><th>target</th>"
        "<th>negated</th><th>强句数</th></tr></thead>"
        f"<tbody>{_html_join(recurrence_rows)}</tbody></table></div>"
        "</div>"
        "</section>"
    )


def render_eval_and_audit(data: ObservatoryData) -> str:
    group_rows = []
    for score in data.loo.group_scores:
        group_rows.append(
            "<tr>"
            + _cell(score.group)
            + _cell(f"{score.correct}/{score.scoreable}", "num")
            + _cell(_fmt_float(score.accuracy), "num")
            + "</tr>"
        )
    group_rows.append(
        "<tr class=\"total\">"
        + _cell("overall")
        + _cell(f"{data.loo.overall_correct}/{data.loo.overall_scoreable}", "num")
        + _cell(_fmt_float(data.loo.overall_accuracy), "num")
        + "</tr>"
    )

    pair_rows = []
    for result in data.audit.pair_results:
        if not result.non_vacuous:
            status, class_name = "VACUOUS", "bad"
        elif result.overmerge_detected:
            status, class_name = "OVERMERGE", "overmerge"
        else:
            status, class_name = "ok", "ok"
        pair_rows.append(
            "<tr>"
            + _cell(result.pair_id)
            + _cell(f"{result.item_id_x} / {result.item_id_y}")
            + _cell(sorted(result.signature_x))
            + _cell(sorted(result.signature_y))
            + _cell(status, class_name)
            + "</tr>"
        )

    paraphrase_rows = []
    for result in data.audit.paraphrase_results:
        if not result.non_vacuous:
            status, class_name = "VACUOUS", "bad"
        elif result.oversplit_detected:
            status, class_name = "OVERSPLIT", "bad"
        else:
            status, class_name = "ok", "ok"
        paraphrase_rows.append(
            "<tr>"
            + _cell(result.pair_id)
            + _cell(f"{result.item_id_x} / {result.item_id_y}")
            + _cell(sorted(result.signature_x))
            + _cell(sorted(result.signature_y))
            + _cell(status, class_name)
            + "</tr>"
        )

    return (
        "<section>"
        "<h2>4. 评测与审计</h2>"
        "<div class=\"two-col\">"
        "<div><h3>留一法分组准确率</h3><table>"
        "<thead><tr><th>组</th><th>正确/可计分</th><th>准确率</th>"
        f"</tr></thead><tbody>{_html_join(group_rows)}</tbody></table></div>"
        "<div><h3>审计总览</h3>"
        f"<p>contrast pairs: {len(data.audit.pair_results)} / "
        f"paraphrase pairs: {len(data.audit.paraphrase_results)} / "
        f"global collisions: {len(data.audit.global_collisions)} / "
        f"audit_passed="
        f"<span class=\"{_status_class(data.audit.audit_passed)}\">"
        f"{data.audit.audit_passed}</span></p></div>"
        "</div>"
        "<h3>9 对比对</h3><table>"
        "<thead><tr><th>pair</th><th>items</th><th>signature x</th>"
        "<th>signature y</th><th>status</th></tr></thead>"
        f"<tbody>{_html_join(pair_rows)}</tbody></table>"
        "<h3>2 同义对</h3><table>"
        "<thead><tr><th>pair</th><th>items</th><th>signature x</th>"
        "<th>signature y</th><th>status</th></tr></thead>"
        f"<tbody>{_html_join(paraphrase_rows)}</tbody></table>"
        "</section>"
    )


def _m1_verdict_map(result: Dict[str, object]) -> Dict[str, Tuple[bool, Tuple]]:
    return {
        item["item_id"]: (correct, winners)
        for item, correct, winners in result["verdicts"]
    }


def render_m1_generalization(data: ObservatoryData) -> str:
    strict = data.m1.strict
    few_shot = data.m1.few_shot
    strict_by_id = _m1_verdict_map(strict)
    few_shot_by_id = _m1_verdict_map(few_shot)
    rows = []
    for item, _, _ in strict["verdicts"]:
        strict_correct, strict_winners = strict_by_id[item["item_id"]]
        few_correct, few_winners = few_shot_by_id[item["item_id"]]
        strict_label = "; ".join(_winner_tuple_label(w) for w in strict_winners)
        few_label = "; ".join(_winner_tuple_label(w) for w in few_winners)
        rows.append(
            "<tr>"
            + _cell(item["item_id"])
            + _cell(item["group"])
            + _cell(item["text"])
            + _cell(strict_label)
            + _cell(str(strict_correct), _bool_class(strict_correct))
            + _cell(few_label)
            + _cell(str(few_correct), _bool_class(few_correct))
            + "</tr>"
        )

    group_names = sorted(set(strict["groups"]) | set(few_shot["groups"]))
    group_rows = []
    for group in group_names:
        strict_correct, strict_total = strict["groups"].get(group, (0, 0))
        few_correct, few_total = few_shot["groups"].get(group, (0, 0))
        group_rows.append(
            "<tr>"
            + _cell(group)
            + _cell(f"{strict_correct}/{strict_total}", "num")
            + _cell(f"{few_correct}/{few_total}", "num")
            + "</tr>"
        )
    group_rows.append(
        "<tr class=\"total\">"
        + _cell("marker groups")
        + _cell(f"{strict['marker_correct']}/{strict['marker_total']}", "num")
        + _cell(f"{few_shot['marker_correct']}/{few_shot['marker_total']}", "num")
        + "</tr>"
    )
    group_rows.append(
        "<tr class=\"total\">"
        + _cell("profile_prenominal")
        + _cell(f"{strict['profile_correct']}/{strict['profile_total']}", "num")
        + _cell(f"{few_shot['profile_correct']}/{few_shot['profile_total']}", "num")
        + "</tr>"
    )

    return (
        "<section>"
        "<h2>5. M1 泛化考试</h2>"
        f"<p>verdict=<span class=\"ok\">{escape(data.m1.verdict)}</span></p>"
        "<div class=\"two-col\">"
        "<div><h3>分组准确率</h3><table>"
        "<thead><tr><th>组</th><th>zero-shot</th><th>few-shot</th>"
        f"</tr></thead><tbody>{_html_join(group_rows)}</tbody></table></div>"
        "<div><h3>条件</h3>"
        f"<p>strict marker accuracy: {_fmt_float(strict['marker_accuracy'])}</p>"
        "<p>few-shot profile exposure uses raw probe texts only, through the "
        "existing M1 check data path.</p></div>"
        "</div>"
        "<table>"
        "<thead><tr><th>id</th><th>组</th><th>句子</th>"
        "<th>zero-shot 胜者</th><th>zero-shot 判分</th>"
        "<th>few-shot 胜者</th><th>few-shot 判分</th></tr></thead>"
        f"<tbody>{_html_join(rows)}</tbody></table>"
        "</section>"
    )


def render_m2_arbitration(data: ObservatoryData) -> str:
    dose_rows = []
    for cap in CAP_GRID:
        (bs, bt), (bo, bot), _ = data.m2.results[cap]["B"]
        (cs, ct), (co, cot), _ = data.m2.results[cap]["C"]
        dose_rows.append(
            "<tr>"
            + _cell(cap, "num")
            + _cell(f"{bs}/{bt}", "num")
            + _cell(f"{bo}/{bot}", "num")
            + _cell(f"{cs}/{ct}", "num")
            + _cell(f"{co}/{cot}", "num")
            + "</tr>"
        )

    toxic_rows = []
    for row in data.m2.toxic_votes:
        toxic_rows.append(
            "<tr>"
            + _cell(row.role_type)
            + _cell(row.source_term)
            + _cell(row.target_term)
            + _cell(str(row.negated))
            + _cell(_fmt_float(row.vote), "num")
            + "</tr>"
        )

    return (
        "<section>"
        "<h2>6. M2 仲裁战</h2>"
        "<div class=\"two-col\">"
        "<div><h3>剂量-响应</h3><table>"
        "<thead><tr><th>cap</th><th>B syntax</th><th>B overall</th>"
        "<th>C syntax</th><th>C overall</th></tr></thead>"
        f"<tbody>{_html_join(dose_rows)}</tbody></table></div>"
        "<div><h3>裁决</h3>"
        f"<p>cap* B={data.m2.cap_b} / cap* C={data.m2.cap_c}</p>"
        f"<p>verdict=<span class=\"ok\">{escape(data.m2.verdict)}</span></p>"
        "<h3>毒票示例</h3>"
        f"<p>{escape(data.m2.toxic_item_id)} / {escape(data.m2.toxic_text)} / "
        f"cap={data.m2.toxic_cap} / slot={escape(data.m2.toxic_slot_key)}</p>"
        "<table><thead><tr><th>role</th><th>source</th><th>target</th>"
        "<th>negated</th><th>vote</th></tr></thead>"
        f"<tbody>{_html_join(toxic_rows)}</tbody></table></div>"
        "</div>"
        "</section>"
    )


def _record_key_label(record: DepositionRecord) -> str:
    role_type, source_term, target_term, negated = record.content_key
    return f"{role_type}: {source_term} -> {target_term} / negated={negated}"


def render_m3_deposition_and_types(data: ObservatoryData) -> str:
    deposit_rows = []
    for record in data.m3.top_records:
        deposit_rows.append(
            "<tr>"
            + _cell(_record_key_label(record))
            + _cell(_fmt_float(record.strength), "num")
            + _cell(record.win_count, "num")
            + _cell(len(record.lineage), "num")
            + "</tr>"
        )

    if data.m3.lineage_record is None:
        lineage_block = '<p class="muted">no record with win_count >= 2</p>'
    else:
        lineage_rows = []
        for entry in data.m3.lineage_entries:
            lineage_rows.append(
                "<tr>"
                + _cell(entry.sentence_ref)
                + _cell(entry.slot_key)
                + _cell(_fmt_float(entry.margin), "num")
                + "</tr>"
            )
        lineage_block = (
            f"<p>{escape(_record_key_label(data.m3.lineage_record))}</p>"
            "<table><thead><tr><th>sentence_ref</th><th>slot_key</th>"
            "<th>margin</th></tr></thead>"
            f"<tbody>{_html_join(lineage_rows)}</tbody></table>"
        )

    apple_rows = []
    for view in data.m3.apple_clusters:
        member_list = "<ul>" + _html_join(
            f"<li>{escape(text)}</li>" for text in view.member_texts
        ) + "</ul>"
        apple_rows.append(
            "<tr>"
            + _cell(view.record.type_id)
            + _cell(view.record.member_count, "num")
            + _cell(_fmt_float(view.record.mean_internal_similarity), "num")
            + f"<td>{member_list}</td>"
            + "</tr>"
        )

    control_rows = []
    for surface in MONOSEMY_CONTROLS:
        control_rows.append(
            "<tr>"
            + _cell(surface)
            + _cell(data.m3.monosemy_counts.get(surface, 0), "num")
            + "</tr>"
        )

    return (
        "<section>"
        "<h2>7. M3 沉积与类型</h2>"
        "<div class=\"two-col\">"
        "<div><h3>沉积库</h3>"
        f"<p>records={data.m3.record_count}</p>"
        "<table><thead><tr><th>内容元组</th><th>strength</th>"
        "<th>win_count</th><th>血统条数</th></tr></thead>"
        f"<tbody>{_html_join(deposit_rows)}</tbody></table></div>"
        "<div><h3>血统展开</h3>"
        f"{lineage_block}</div>"
        "</div>"
        "<div class=\"two-col\">"
        "<div><h3>苹果类型簇</h3><table>"
        "<thead><tr><th>type_id</th><th>成员数</th>"
        "<th>mean_internal_similarity</th><th>成员句原文</th>"
        f"</tr></thead><tbody>{_html_join(apple_rows)}</tbody></table></div>"
        "<div><h3>单态控制</h3><table>"
        "<thead><tr><th>surface</th><th>簇数</th></tr></thead>"
        f"<tbody>{_html_join(control_rows)}</tbody></table></div>"
        "</div>"
        "</section>"
    )


def render_m3d_recall_frame(data: ObservatoryData) -> str:
    frame_rows = []
    for row in data.m3d.rows:
        assignment = row.assignment
        frame_rows.append(
            "<tr>"
            + _cell(row.surface)
            + _cell(row.context)
            + _cell(row.type_id)
            + _cell(row.member_count, "num")
            + _cell(assignment.type_id or "")
            + _cell(_fmt_float(assignment.similarity), "num")
            + _cell(str(assignment.abstained), _bool_class(not assignment.abstained))
            + _cell(assignment.reason)
            + "</tr>"
        )

    winner_rows = []
    for record in data.m3d.frame.recalled_winners[:5]:
        winner_rows.append(
            "<tr>"
            + _cell(_record_key_label(record))
            + _cell(_fmt_float(record.strength), "num")
            + _cell(record.win_count, "num")
            + "</tr>"
        )

    return (
        "<section>"
        "<h2>8. M3d 召回帧示例</h2>"
        f"<p>probe={escape(data.m3d.probe_text)}</p>"
        "<table><thead><tr><th>句内 surface</th><th>上下文</th>"
        "<th>召回类型 type_id</th><th>成员数</th>"
        "<th>归属 type_id</th><th>similarity</th>"
        "<th>abstained</th><th>reason</th></tr></thead>"
        f"<tbody>{_html_join(frame_rows)}</tbody></table>"
        "<h3>召回胜者元组</h3>"
        f"<p>count={len(data.m3d.frame.recalled_winners)} / first 5</p>"
        "<table><thead><tr><th>内容元组</th><th>strength</th>"
        "<th>win_count</th></tr></thead>"
        f"<tbody>{_html_join(winner_rows)}</tbody></table>"
        "</section>"
    )


def render_html(data: ObservatoryData) -> str:
    css = """
body { font-family: "Microsoft YaHei", "Noto Sans CJK SC", Arial, sans-serif;
  margin: 24px; color: #1f2933; background: #fafafa; }
h1, h2, h3, h4 { margin: 16px 0 8px; }
section { margin: 24px 0; }
table { border-collapse: collapse; width: 100%; margin: 8px 0 16px;
  background: #fff; }
th, td { border: 1px solid #d8dee4; padding: 6px 8px; vertical-align: top; }
th { background: #eef2f5; text-align: left; }
code { background: #eef2f5; padding: 1px 3px; border-radius: 3px; }
details { margin: 8px 0; padding: 8px; border: 1px solid #d8dee4;
  background: #fff; }
summary { cursor: pointer; font-weight: 600; }
ul { margin: 0; padding-left: 18px; }
.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.num { text-align: right; font-variant-numeric: tabular-nums; }
.muted { color: #667085; }
.pill { display: inline-block; padding: 1px 6px; border-radius: 4px;
  font-size: 12px; }
.defer { color: #7a4b00; background: #fff3cd; }
.ok { color: #116329; font-weight: 700; }
.bad, .overmerge { color: #a40e26; font-weight: 700; }
.total { font-weight: 700; }
@media (max-width: 900px) { .two-col { grid-template-columns: 1fr; } }
"""
    return (
        "<!doctype html>\n"
        "<html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>微澜观察舱 v2</title>"
        f"<style>{css}</style></head><body>"
        "<h1>微澜观察舱 v2</h1>"
        "<p class=\"muted\">lab 侧静态 HTML。数据来自一次完整 42 句语料运行、"
        "留一法评测、语义审计、分布画像、复现表、M1 泛化、M2 仲裁与 M3 沉积。</p>"
        f"{render_overview(data)}"
        f"{render_competition_details(data)}"
        f"{render_profiles_and_recurrence(data)}"
        f"{render_eval_and_audit(data)}"
        f"{render_m1_generalization(data)}"
        f"{render_m2_arbitration(data)}"
        f"{render_m3_deposition_and_types(data)}"
        f"{render_m3d_recall_frame(data)}"
        "</body></html>\n"
    )


def main() -> int:
    data = collect_data()
    OUTPUT_PATH.write_text(render_html(data), encoding="utf-8")
    print(f"wrote {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
