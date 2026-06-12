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
from typing import Iterable, Tuple

from weilan.lab.eval_20_8d import EvalRun, load_items, run_leave_one_out
from weilan.lab.overmerge_audit_20_8f import (
    OvermergeAuditReport,
    run_overmerge_audit,
)
from weilan.language_ingress.distribution_profile import (
    WordDistributionProfile,
    build_profiles,
)
from weilan.language_ingress.tokenizer import tokenize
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


def _fmt_float(value: float) -> str:
    return f"{value:.3f}"


def _status_class(ok: bool) -> str:
    return "ok" if ok else "bad"


def _html_join(parts: Iterable[str]) -> str:
    return "\n".join(parts)


def _cell(value: object, class_name: str = "") -> str:
    attr = f' class="{class_name}"' if class_name else ""
    return f"<td{attr}>{escape(str(value))}</td>"


def _candidate_label(result: SlotCompetitionResult) -> str:
    winner = next(
        c for c in result.candidates if c.candidate_id == result.final_winner_id
    )
    return (
        f"{winner.role_type}: {winner.source_term} -> {winner.target_term}"
        f" / negated={winner.negated}"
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
        "<title>微澜观察舱 v0</title>"
        f"<style>{css}</style></head><body>"
        "<h1>微澜观察舱 v0</h1>"
        "<p class=\"muted\">lab 侧静态 HTML。数据来自一次完整 42 句语料运行、"
        "留一法评测、语义审计、分布画像与复现表。</p>"
        f"{render_overview(data)}"
        f"{render_competition_details(data)}"
        f"{render_profiles_and_recurrence(data)}"
        f"{render_eval_and_audit(data)}"
        "</body></html>\n"
    )


def main() -> int:
    data = collect_data()
    OUTPUT_PATH.write_text(render_html(data), encoding="utf-8")
    print(f"wrote {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
