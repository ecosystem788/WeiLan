"""QA-1 answer cabin: local read-only frontend for M5a readout.

Run:

    python -m weilan.lab.answer_cabin --store memory_store/
"""

import argparse
from html import escape
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

from weilan.memory.store import load_store
from weilan.speech.readout import ask


ROLES = (
    "agent_of",
    "patient_of",
    "asserts_property_of",
    "modifies",
    "type_of",
    "cause_of",
    "evidence_for",
)
STORE_FILENAME = "semantic_store.json"
PRESETS = (
    (
        "谁咬了人",
        {
            "role_type": "agent_of",
            "target": "咬",
            "join_enabled": "on",
            "join_role": "patient_of",
            "join_source": "人",
            "join_target": "咬",
        },
    ),
    ("谁咬了狗", {
        "role_type": "agent_of",
        "target": "咬",
        "join_enabled": "on",
        "join_role": "patient_of",
        "join_source": "狗",
        "join_target": "咬",
    }),
    ("谁飞", {"role_type": "agent_of", "target": "飞"}),
    ("什么很红", {"role_type": "asserts_property_of", "source": "红"}),
    ("苹果是什么", {"role_type": "type_of", "source": "苹果"}),
    (
        "苹果不红吗",
        {
            "role_type": "asserts_property_of",
            "source": "红",
            "target": "苹果",
            "negated": "on",
        },
    ),
)


def _first(params, name, default=""):
    values = params.get(name)
    if not values:
        return default
    return values[0]


def _term(value):
    stripped = value.strip()
    return stripped if stripped else None


def _checked(params, name):
    return name in params


def _selected(current, value):
    return " selected" if current == value else ""


def _check_attr(enabled):
    return " checked" if enabled else ""


def _sentence_original(sentence_ref):
    parts = sentence_ref.split(":", 2)
    if len(parts) == 3:
        return parts[2]
    return sentence_ref


def _render_role_options(current):
    return "\n".join(
        f'<option value="{escape(role)}"{_selected(current, role)}>{escape(role)}</option>'
        for role in ROLES
    )


def _preset_href(params):
    return "/?" + urlencode(params)


def _render_presets():
    links = "\n".join(
        f'<a class="preset" href="{escape(_preset_href(params))}">{escape(label)}</a>'
        for label, params in PRESETS
    )
    return f"""
    <nav class="presets" aria-label="quick questions">
      <div class="section-title">快捷问题</div>
      <div class="preset-row">{links}</div>
    </nav>
    """


def _render_form(params):
    role_type = _first(params, "role_type", ROLES[0])
    if role_type not in ROLES:
        role_type = ROLES[0]
    source = _first(params, "source")
    target = _first(params, "target")
    join_role = _first(params, "join_role", ROLES[1])
    if join_role not in ROLES:
        join_role = ROLES[1]
    join_source = _first(params, "join_source")
    join_target = _first(params, "join_target")
    negated = _checked(params, "negated")
    join_enabled = _checked(params, "join_enabled")
    join_negated = _checked(params, "join_negated")

    return f"""
    <form method="get" class="query-form">
      <div class="field">
        <label for="role_type">role_type</label>
        <select id="role_type" name="role_type">{_render_role_options(role_type)}</select>
      </div>
      <div class="field">
        <label for="source">source</label>
        <input id="source" name="source" value="{escape(source)}" placeholder="wh">
      </div>
      <div class="field">
        <label for="target">target</label>
        <input id="target" name="target" value="{escape(target)}" placeholder="wh">
      </div>
      <label class="check"><input type="checkbox" name="negated"{_check_attr(negated)}> negated</label>
      <div class="join-block">
        <label class="check"><input type="checkbox" name="join_enabled"{_check_attr(join_enabled)}> same-sentence join</label>
        <div class="join-grid">
          <div class="field">
            <label for="join_role">join role_type</label>
            <select id="join_role" name="join_role">{_render_role_options(join_role)}</select>
          </div>
          <div class="field">
            <label for="join_source">join source</label>
            <input id="join_source" name="join_source" value="{escape(join_source)}">
          </div>
          <div class="field">
            <label for="join_target">join target</label>
            <input id="join_target" name="join_target" value="{escape(join_target)}">
          </div>
          <label class="check join-negated"><input type="checkbox" name="join_negated"{_check_attr(join_negated)}> join negated</label>
        </div>
      </div>
      <button type="submit">Ask</button>
    </form>
    """


def _query_value(value):
    return "wh" if value is None else value


def _render_query_summary(query):
    if query is None:
        return """
        <section class="empty-state">
          <div class="section-title">当前查询</div>
          <p>选择快捷问题或填写结构查询。</p>
        </section>
        """
    join = query["same_sentence_as"]
    join_text = "none"
    if join is not None:
        join_role, join_source, join_target, join_negated = join
        join_text = (
            f"{join_role}("
            f"{escape(join_source)}, {escape(join_target)}, "
            f"negated={str(join_negated).lower()})"
        )
    return f"""
    <section class="query-summary">
      <div class="section-title">当前查询</div>
      <div class="query-grid">
        <div><span>role</span><strong>{escape(query["role_type"])}</strong></div>
        <div><span>source</span><strong>{escape(_query_value(query["source_term"]))}</strong></div>
        <div><span>target</span><strong>{escape(_query_value(query["target_term"]))}</strong></div>
        <div><span>negated</span><strong>{str(query["negated"]).lower()}</strong></div>
      </div>
      <div class="join-summary"><span>same_sentence_as</span><strong>{join_text}</strong></div>
    </section>
    """


def _render_answer(answer, index):
    gate_class = "gate-pass" if answer.gate_passed else "gate-stop"
    gate_text = "PASS" if answer.gate_passed else "NO"
    rows = []
    for source in answer.sources:
        rows.append(
            "<tr class=\"lineage-row\">"
            f"<td>{escape(_sentence_original(source.sentence_ref))}</td>"
            f"<td>{escape(source.slot_key)}</td>"
            f"<td>{source.margin:.6g}</td>"
            "</tr>"
        )
    lineage_rows = "\n".join(rows)
    return f"""
    <article class="answer-card">
      <div class="answer-head">
        <div>
          <div class="answer-index">answer {index}</div>
          <div class="answered-term">{escape(answer.answered_term)}</div>
          <div class="tuple-line">
            {escape(answer.role_type)}({escape(answer.source_term)}, {escape(answer.target_term)})
            · negated={str(answer.negated).lower()}
          </div>
        </div>
        <div class="gate {gate_class}">gate {gate_text}</div>
      </div>
      <dl class="metrics">
        <div><dt>strength</dt><dd>{answer.strength:.6g}</dd></div>
        <div><dt>source_count</dt><dd>{answer.source_count}</dd></div>
        <div><dt>win_count</dt><dd>{answer.win_count}</dd></div>
      </dl>
      <details class="lineage-detail">
        <summary>lineage rows: {len(answer.sources)}</summary>
        <table>
          <thead>
            <tr><th>source sentence</th><th>slot</th><th>margin</th></tr>
          </thead>
          <tbody>{lineage_rows}</tbody>
        </table>
      </details>
    </article>
    """


def _render_readout(readout):
    if readout is None:
        return ""
    if readout.abstained:
        return (
            '<section class="abstention">'
            "<h2>库中无据</h2>"
            f"<p>reason: {escape(readout.reason)}</p>"
            "</section>"
        )
    cards = "\n".join(
        _render_answer(answer, index)
        for index, answer in enumerate(readout.answers, start=1)
    )
    return f"""
    <div class="answer-toolbar">
      <span>{len(readout.answers)} answer(s)</span>
      <button type="button" data-lineage="open">展开血统</button>
      <button type="button" data-lineage="close">收起血统</button>
    </div>
    {cards}
    """


def _build_query(params):
    role_type = _first(params, "role_type", ROLES[0])
    if role_type not in ROLES:
        return None, "unknown role_type"

    same_sentence_as = None
    if _checked(params, "join_enabled"):
        join_role = _first(params, "join_role")
        join_source = _term(_first(params, "join_source"))
        join_target = _term(_first(params, "join_target"))
        if join_role not in ROLES:
            return None, "unknown join role_type"
        if join_source is None or join_target is None:
            return None, "same-sentence join requires a complete four-tuple"
        same_sentence_as = (
            join_role,
            join_source,
            join_target,
            _checked(params, "join_negated"),
        )

    return {
        "role_type": role_type,
        "source_term": _term(_first(params, "source")),
        "target_term": _term(_first(params, "target")),
        "negated": _checked(params, "negated"),
        "same_sentence_as": same_sentence_as,
    }, None


def _page(params, store_dir, records, readout, query, error):
    store_path = store_dir / STORE_FILENAME
    banner = ""
    if error is not None:
        banner = f'<section class="error">{escape(error)}</section>'
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>微澜问答舱</title>
  <style>
    :root {{
      color-scheme: light;
      --ink: #1d252c;
      --muted: #5d6872;
      --line: #d7dde3;
      --panel: #f7f9fb;
      --accent: #15616d;
      --ok: #1f7a4d;
      --stop: #9b3a2f;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: #ffffff;
      color: var(--ink);
      font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 15px;
      line-height: 1.5;
    }}
    main {{
      width: min(1120px, calc(100% - 32px));
      margin: 0 auto;
      padding: 24px 0 40px;
    }}
    header {{
      display: flex;
      justify-content: space-between;
      gap: 16px;
      align-items: flex-start;
      padding-bottom: 18px;
      border-bottom: 1px solid var(--line);
    }}
    h1 {{
      margin: 0 0 6px;
      font-size: 28px;
      font-weight: 700;
    }}
    .store {{
      color: var(--muted);
      overflow-wrap: anywhere;
    }}
    .count {{
      min-width: 100px;
      text-align: right;
      color: var(--accent);
      font-weight: 700;
    }}
    .query-form {{
      display: grid;
      grid-template-columns: minmax(180px, 1fr) minmax(150px, 1fr) minmax(150px, 1fr) auto;
      gap: 12px;
      align-items: end;
      margin: 20px 0;
      padding: 16px;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
    }}
    .presets {{
      margin: 18px 0 0;
      padding-bottom: 2px;
    }}
    .section-title {{
      margin-bottom: 8px;
      color: var(--muted);
      font-size: 12px;
      font-weight: 800;
      text-transform: uppercase;
    }}
    .preset-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .preset {{
      display: inline-flex;
      align-items: center;
      min-height: 32px;
      padding: 5px 10px;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: #fff;
      color: var(--accent);
      font-weight: 700;
      text-decoration: none;
    }}
    .preset:hover {{ border-color: var(--accent); }}
    .field {{
      display: grid;
      gap: 4px;
    }}
    label {{
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
    }}
    input, select, button {{
      height: 36px;
      border: 1px solid #b9c2ca;
      border-radius: 6px;
      background: #fff;
      color: var(--ink);
      font: inherit;
    }}
    input, select {{ padding: 0 10px; }}
    button {{
      padding: 0 18px;
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
      font-weight: 700;
      cursor: pointer;
    }}
    .query-summary, .empty-state {{
      margin: 0 0 16px;
      padding: 14px 16px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
    }}
    .empty-state p {{
      margin: 0;
      color: var(--muted);
    }}
    .query-grid {{
      display: grid;
      grid-template-columns: repeat(4, minmax(120px, 1fr));
      gap: 8px;
    }}
    .query-grid div, .join-summary {{
      padding: 8px 10px;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: var(--panel);
    }}
    .query-summary span {{
      display: block;
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
    }}
    .query-summary strong {{
      display: block;
      margin-top: 2px;
      overflow-wrap: anywhere;
    }}
    .join-summary {{
      margin-top: 8px;
    }}
    .check {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      height: 36px;
      color: var(--ink);
      font-size: 14px;
      text-transform: none;
    }}
    .check input {{
      width: 16px;
      height: 16px;
    }}
    .join-block {{
      grid-column: 1 / -1;
      display: grid;
      gap: 10px;
      padding-top: 8px;
      border-top: 1px solid var(--line);
    }}
    .join-grid {{
      display: grid;
      grid-template-columns: minmax(180px, 1fr) minmax(150px, 1fr) minmax(150px, 1fr) auto;
      gap: 12px;
      align-items: end;
    }}
    .join-negated {{ align-self: end; }}
    .error, .abstention {{
      margin: 16px 0;
      padding: 16px;
      border: 1px solid #dfb7b0;
      background: #fff4f2;
      border-radius: 8px;
    }}
    .abstention h2 {{
      margin: 0 0 4px;
      font-size: 24px;
    }}
    .abstention p {{ margin: 0; color: var(--muted); }}
    .answer-card {{
      margin: 14px 0;
      padding: 16px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fff;
    }}
    .answer-toolbar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      margin: 14px 0 8px;
      color: var(--muted);
      font-weight: 700;
    }}
    .answer-toolbar button {{
      height: 30px;
      padding: 0 10px;
      background: #fff;
      border-color: var(--line);
      color: var(--accent);
    }}
    .answer-head {{
      display: flex;
      justify-content: space-between;
      gap: 16px;
      align-items: flex-start;
    }}
    .answer-index {{
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
    }}
    .answered-term {{
      font-size: 36px;
      font-weight: 800;
      line-height: 1.1;
      margin-top: 2px;
      overflow-wrap: anywhere;
    }}
    .tuple-line {{
      margin-top: 7px;
      color: var(--muted);
      font-size: 13px;
      overflow-wrap: anywhere;
    }}
    .gate {{
      min-width: 92px;
      padding: 6px 10px;
      border-radius: 6px;
      color: #fff;
      text-align: center;
      font-weight: 800;
    }}
    .gate-pass {{ background: var(--ok); }}
    .gate-stop {{ background: var(--stop); }}
    .metrics {{
      display: grid;
      grid-template-columns: repeat(3, minmax(120px, 1fr));
      gap: 10px;
      margin: 16px 0;
    }}
    .metrics div {{
      padding: 10px;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 6px;
    }}
    dt {{
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
    }}
    dd {{
      margin: 2px 0 0;
      font-size: 18px;
      font-weight: 700;
    }}
    summary {{
      cursor: pointer;
      color: var(--accent);
      font-weight: 700;
    }}
    table {{
      width: 100%;
      margin-top: 10px;
      border-collapse: collapse;
      table-layout: fixed;
    }}
    th, td {{
      padding: 9px 8px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
      overflow-wrap: anywhere;
    }}
    th {{
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
    }}
    th:nth-child(1), td:nth-child(1) {{ width: 68%; }}
    th:nth-child(2), td:nth-child(2) {{ width: 20%; }}
    th:nth-child(3), td:nth-child(3) {{ width: 12%; }}
    @media (max-width: 760px) {{
      header, .answer-head {{ display: block; }}
      .count {{ margin-top: 10px; text-align: left; }}
      .query-form, .join-grid, .metrics, .query-grid {{ grid-template-columns: 1fr; }}
      .answer-toolbar {{
        display: grid;
        grid-template-columns: 1fr 1fr;
      }}
      .answer-toolbar span {{ grid-column: 1 / -1; }}
      .answered-term {{ font-size: 30px; }}
      .gate {{ margin-top: 12px; width: fit-content; }}
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <div>
        <h1>微澜问答舱</h1>
        <div class="store">{escape(str(store_path))}</div>
      </div>
      <div class="count">{len(records)} records</div>
    </header>
    {_render_presets()}
    {_render_form(params)}
    {banner}
    {_render_query_summary(query)}
    <section class="answers">
      {_render_readout(readout)}
    </section>
  </main>
  <script>
    for (const button of document.querySelectorAll("[data-lineage]")) {{
      button.addEventListener("click", () => {{
        const open = button.dataset.lineage === "open";
        for (const item of document.querySelectorAll(".lineage-detail")) {{
          item.open = open;
        }}
      }});
    }}
  </script>
</body>
</html>"""


class AnswerCabinHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path not in ("", "/"):
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        params = parse_qs(parsed.query, keep_blank_values=True)
        store_dir = self.server.store_dir
        error = None
        query = None
        try:
            records = load_store(store_dir / STORE_FILENAME)
        except Exception as exc:
            records = {}
            error = f"store load failed: {exc}"

        readout = None
        if "role_type" in params and error is None:
            query, query_error = _build_query(params)
            if query_error is not None:
                error = query_error
                query = None
            else:
                readout = ask(records, **query)

        body = _page(params, store_dir, records, readout, query, error).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Serve the WeiLan answer cabin.")
    parser.add_argument("--store", default="memory_store", help="store directory")
    parser.add_argument("--host", default="127.0.0.1", help="bind host")
    parser.add_argument("--port", type=int, default=8765, help="bind port")
    args = parser.parse_args(argv)

    store_dir = Path(args.store).expanduser()
    if not store_dir.is_absolute():
        store_dir = Path.cwd() / store_dir
    store_dir = store_dir.resolve()

    server = ThreadingHTTPServer((args.host, args.port), AnswerCabinHandler)
    server.store_dir = store_dir
    url = f"http://{args.host}:{args.port}/"
    print(f"answer cabin: {url}")
    print(f"store: {store_dir / STORE_FILENAME}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
