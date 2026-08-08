"""Trace viewer v0 — a static HTML renderer over a trunk-API trace JSONL.

Implements the stepped-disclosure UI contract from
``docs/PLAN_TRUNK_AND_HEADS.md`` §17 ("Prophecy provenance UI — stepped
disclosure"): one self-contained HTML page, four nested progressive-disclosure
levels, native ``<details>/<summary>`` as the disclosure mechanism, no
network, no server.

    Level 0 (open)      — the answer/prophecy text, head, register/armed
                           fraction if present, model + turn count.
    Level 1 (collapsed)  — "the path": sidecar.ontological_path (§16.2) when
                           present, else the context-assembler provenance.
    Level 2 (collapsed)  — "the material": tool calls in order, cited cards
                           (verified vs. unverified/rejected), anything
                           generated (proposal-lifecycle tool calls).
    Level 3 (collapsed)  — "raw": pretty-printed JSON of every trace record.

Data-availability note (read this before "fixing" a missing field): the
trunk's trace writer (``prime_radiant.trunk.api._write_trace``) persists the
*names* of the sidecar's keys in the ``meta`` record (``sidecar_keys``) but
not the sidecar's values — ``HeadResult.sidecar`` (inline-citation detail,
a future ``ontological_path``, prophecy briefs, …) lives only in the
in-process return value, not in the JSONL. This viewer therefore treats the
trace file as the single source of truth and reconstructs what it can from
what is actually written to disk (e.g. re-deriving verified/unverified inline
citations by cross-checking ``[cite_*:...]`` markers in the final answer text
against the authoritative ``final.cited_card_ids`` list) rather than assuming
sidecar contents are available. Anything genuinely absent renders as an
honest "not recorded" instead of guessing or crashing.

CLI:    uv run python scripts/trace_viewer.py <trace.jsonl> [-o out.html]
Import: from scripts.trace_viewer import render_trace
"""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path
from typing import Any

# --------------------------------------------------------------------------- #
# Trace record kinds (per prime_radiant.trunk.api._write_trace):
#   meta       — one per trace: trace_id, head, question, provider, model,
#                corpus_manifest_hash, context_assembler, context_provenance,
#                sidecar_keys (list[str]).
#   assistant  — one per model turn that produced text: turn, content.
#   tool_call  — one per dispatched tool call: turn, name, arguments,
#                response, call_id.
#   final      — one per trace: text, cited_card_ids, turn_count, stop_reason.
# Any other "record" value (or a line WS7/future work adds, e.g. a future
# "sidecar" record) is unknown to this viewer and is only ever shown in
# Level 3 — never silently dropped, never assumed to match a known shape.
# --------------------------------------------------------------------------- #

_KNOWN_KINDS = {"meta", "assistant", "tool_call", "final"}

#: Inline citation markers Gemma emits in prose, e.g.
#: ``[cite_machine:machine:dutch-republic-1581]`` or the function-call shape
#: ``[cite_coupling(src="…", dst="…")]``. Mirrors (independently, so this
#: viewer has no import-time dependency on the trunk) the marker grammar in
#: ``prime_radiant.trunk.citations``.
_MARKER_RE = re.compile(r"\[(cite_[a-z_]+)\s*[:(]\s*([^\]]+?)\)?\]")
_BARE_MARKER_RE = re.compile(r"\[(cite_[a-z_]+)\]")
_ID_RE = re.compile(
    r"\b((?:machine|place|path|instance|snapshot|coupling|cross_era)"
    r":[A-Za-z0-9][A-Za-z0-9_./-]*)"
)
_EDGE_PREFIXES = ("coupling:", "cross_era:")

_BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
_CODE_RE = re.compile(r"`([^`]+?)`")
_CITE_SPAN_RE = re.compile(r"\[cite_[a-z_]+[^\]]*\]")
_BULLET_RE = re.compile(r"^\s*[*\-]\s+")


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #


def _load_records(trace_path: Path) -> list[dict[str, Any]]:
    """Parse the JSONL trace, one dict per line.

    A line that fails to parse becomes a synthetic ``record: "unparsable"``
    entry (never dropped, never crashes the render) so Level 3 can still show
    it and a reader can see exactly what was on disk.
    """
    records: list[dict[str, Any]] = []
    text = trace_path.read_text(encoding="utf-8")
    for lineno, raw in enumerate(text.splitlines(), start=1):
        raw = raw.strip()
        if not raw:
            continue
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            records.append(
                {"record": "unparsable", "line": lineno, "raw": raw, "error": str(exc)}
            )
            continue
        if not isinstance(parsed, dict):
            parsed = {"record": "unparsable", "line": lineno, "raw": raw}
        records.append(parsed)
    return records


def _first(records: list[dict[str, Any]], kind: str) -> dict[str, Any]:
    for r in records:
        if r.get("record") == kind:
            return r
    return {}


def _all(records: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [r for r in records if r.get("record") == kind]


def _find_nested(records: list[dict[str, Any]], key: str) -> Any:
    """Best-effort lookup of ``key`` at top level or under a ``sidecar`` dict.

    Used for fields the plan documents as sidecar-carried (``ontological_path``,
    ``register``, ``armed_fraction``) that the current trace writer does not
    persist, but a future record shape might place directly on ``meta``/
    ``final``, nested under a ``sidecar`` key, or on a dedicated record kind.
    Returns ``None`` if not found anywhere — the honest "absent" signal.
    """
    for r in records:
        if key in r:
            return r[key]
        sidecar = r.get("sidecar")
        if isinstance(sidecar, dict) and key in sidecar:
            return sidecar[key]
    return None


# --------------------------------------------------------------------------- #
# Small rendering utilities
# --------------------------------------------------------------------------- #


def _esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=False)


def _esc_attr(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _pretty_json(obj: Any) -> str:
    return html.escape(json.dumps(obj, indent=2, ensure_ascii=False, default=str))


def _not_recorded(label: str = "not recorded") -> str:
    return f'<span class="not-recorded">({_esc(label)})</span>'


def _truncate(text: str, limit: int = 220) -> str:
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def _chip(text: str, cls: str = "") -> str:
    classes = "chip" + (f" {cls}" if cls else "")
    return f'<span class="{classes}">{_esc(text)}</span>'


def _ok_badge(ok: bool) -> str:
    return '<span class="badge ok">ok</span>' if ok else '<span class="badge fail">failed</span>'


# --------------------------------------------------------------------------- #
# Markdown-ish rendering (Level 0 answer text)
# --------------------------------------------------------------------------- #


def _inline_markdown(escaped_text: str) -> str:
    """Apply bold/code/citation-marker styling to already-HTML-escaped text."""
    text = _CITE_SPAN_RE.sub(
        lambda m: f'<span class="cite-marker">{m.group(0)}</span>', escaped_text
    )
    text = _BOLD_RE.sub(r"<strong>\1</strong>", text)
    text = _CODE_RE.sub(r"<code>\1</code>", text)
    return text


def render_markdown_ish(text: str | None) -> str:
    """A tiny converter: paragraphs, ``**bold**``, `` `code` ``, ``*`` bullet lists.

    Deliberately not a full Markdown implementation — just enough structure
    for prose answers/prophecies to read cleanly.
    """
    if not text or not text.strip():
        return f"<p>{_not_recorded('no answer text recorded')}</p>"
    escaped = _esc(text)
    blocks = re.split(r"\n\s*\n", escaped.strip())
    parts: list[str] = []
    for block in blocks:
        lines = [ln for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        if all(_BULLET_RE.match(ln) for ln in lines):
            items = [_BULLET_RE.sub("", ln) for ln in lines]
            parts.append(
                "<ul>" + "".join(f"<li>{_inline_markdown(i)}</li>" for i in items) + "</ul>"
            )
        else:
            paragraph = " ".join(ln.strip() for ln in lines)
            parts.append(f"<p>{_inline_markdown(paragraph)}</p>")
    return "\n".join(parts) if parts else f"<p>{_not_recorded()}</p>"


# --------------------------------------------------------------------------- #
# Citation reconciliation (Level 2)
# --------------------------------------------------------------------------- #


def _extract_markers(text: str) -> list[dict[str, Any]]:
    """Every ``[cite_*…]`` marker in ``text``, bracketed-payload or bare."""
    markers: list[dict[str, Any]] = []
    spans: list[tuple[int, int]] = []
    for m in _MARKER_RE.finditer(text):
        payload = m.group(2).strip()
        markers.append({"tool": m.group(1), "raw": payload, "ids": _ID_RE.findall(payload)})
        spans.append(m.span())
    for m in _BARE_MARKER_RE.finditer(text):
        if any(s <= m.start() < e for s, e in spans):
            continue
        # No live KG here to do the trunk's lookbehind association — an
        # honest degrade: record the bare marker, no ids to check.
        markers.append({"tool": m.group(1), "raw": "", "ids": []})
    return markers


def _reconcile_inline_citations(
    final_text: str, cited_card_ids: list[str]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Split markers found in ``final_text`` into verified / unverified.

    ``cited_card_ids`` (from the ``final`` record) is the trunk's own
    post-verification result — it already merges successful ``cite_*`` tool
    calls with inline markers the live KG confirmed at run time. A marker
    counts as verified here iff every id it names made it into that list.
    """
    cited_set = set(cited_card_ids or [])
    verified: list[dict[str, Any]] = []
    unverified: list[dict[str, Any]] = []
    for marker in _extract_markers(final_text or ""):
        ids = marker["ids"]
        if not ids:
            unverified.append(
                {**marker, "reason": "marker names no id-shaped token to check"}
            )
            continue
        missing = [i for i in ids if i not in cited_set]
        if missing:
            unverified.append(
                {
                    **marker,
                    "reason": "id(s) not in this trace's verified cited_card_ids: "
                    + ", ".join(missing),
                }
            )
        else:
            verified.append(marker)
    return verified, unverified


# --------------------------------------------------------------------------- #
# Level 0 — the pronouncement
# --------------------------------------------------------------------------- #


def _render_level0(records: list[dict[str, Any]], meta: dict[str, Any], final: dict[str, Any]) -> str:
    answer_text = final.get("text")
    if not answer_text:
        assistant_turns = _all(records, "assistant")
        answer_text = assistant_turns[-1]["content"] if assistant_turns else None

    head = meta.get("head")
    model = meta.get("model")
    turn_count = final.get("turn_count")
    stop_reason = final.get("stop_reason")
    register = _find_nested(records, "register")
    armed_fraction = _find_nested(records, "armed_fraction")

    badges = [f'<span class="badge head">{_esc(head) if head else "head: not recorded"}</span>']
    if register:
        badges.append(f'<span class="badge register">register: {_esc(register)}</span>')
    if armed_fraction is not None:
        badges.append(f'<span class="badge armed">armed fraction: {_esc(armed_fraction)}</span>')
    badges_html = " ".join(badges)

    meta_line = (
        f"model: {_esc(model) if model else _not_recorded()}"
        f" &middot; turns: {_esc(turn_count) if turn_count is not None else _not_recorded()}"
    )
    if stop_reason:
        meta_line += f" &middot; stopped: {_esc(stop_reason)}"

    return f"""
<div class="level0">
  <div class="badges">{badges_html}</div>
  <div class="answer">{render_markdown_ish(answer_text)}</div>
  <div class="run-meta">{meta_line}</div>
</div>
""".strip()


# --------------------------------------------------------------------------- #
# Level 1 — the path
# --------------------------------------------------------------------------- #


def _render_ontological_path(path: Any) -> str:
    if isinstance(path, dict):
        grammar = path.get("grammar") or path.get("grammar_id") or path.get("id")
        chain: list[Any] | None = None
        for key in ("bound_nodes", "nodes", "chain", "path"):
            value = path.get(key)
            if isinstance(value, list) and value:
                chain = value
                break
        parts = []
        if grammar:
            parts.append(f'<div class="kv"><span class="k">grammar</span><span class="v">{_esc(grammar)}</span></div>')
        if chain:
            chain_html = " &rarr; ".join(_chip(str(node)) for node in chain)
            parts.append(f'<div class="chain">{chain_html}</div>')
        remaining = {k: v for k, v in path.items() if k not in {"grammar", "grammar_id", "id", "bound_nodes", "nodes", "chain", "path"}}
        if remaining:
            parts.append(f"<pre>{_pretty_json(remaining)}</pre>")
        if parts:
            return "\n".join(parts)
    # Unknown shape (or a bare list/string) — show it rather than hide it.
    return f"<pre>{_pretty_json(path)}</pre>"


def _render_level1(records: list[dict[str, Any]], meta: dict[str, Any]) -> str:
    ontological_path = _find_nested(records, "ontological_path")
    if ontological_path:
        return f"""
<div class="level1">
  <p class="section-lede">Ontological path walked (plan §16):</p>
  {_render_ontological_path(ontological_path)}
</div>
""".strip()

    context_assembler = meta.get("context_assembler")
    provenance = meta.get("context_provenance")
    rows = ""
    if isinstance(provenance, dict) and provenance:
        rows = "\n".join(
            f'<div class="kv"><span class="k">{_esc(k)}</span><span class="v">{_esc(v)}</span></div>'
            for k, v in provenance.items()
        )
    else:
        rows = f"<p>{_not_recorded('no context provenance recorded')}</p>"

    return f"""
<div class="level1">
  <p class="section-lede">digest context (no ontological path recorded)</p>
  <div class="kv"><span class="k">context_assembler</span><span class="v">{_esc(context_assembler) if context_assembler else _not_recorded()}</span></div>
  {rows}
</div>
""".strip()


# --------------------------------------------------------------------------- #
# Level 2 — the material
# --------------------------------------------------------------------------- #


def _summarize_response(response: Any) -> str:
    if not isinstance(response, dict):
        return _truncate(repr(response))
    if "error" in response:
        err = response["error"]
        if isinstance(err, dict):
            return f"error: {err.get('code', '?')} — {err.get('message', '')}"
        return f"error: {err}"
    if "result" in response:
        result = response["result"]
        if isinstance(result, list):
            return f"result: list of {len(result)} item(s)"
        if isinstance(result, dict):
            keys = ", ".join(list(result.keys())[:6])
            return f"result: object with keys [{keys}]"
        return f"result: {_truncate(repr(result))}"
    keys = ", ".join(list(response.keys())[:6])
    return f"response with keys [{keys}]" if keys else "(empty response)"


def _render_tool_calls(tool_calls: list[dict[str, Any]]) -> str:
    if not tool_calls:
        return f"<p>{_not_recorded('no tool calls recorded')}</p>"
    rows = []
    for record in tool_calls:
        name = record.get("name", "?")
        turn = record.get("turn")
        arguments = record.get("arguments") or {}
        response = record.get("response") or {}
        ok = "error" not in response if isinstance(response, dict) else True
        args_line = _esc(json.dumps(arguments, ensure_ascii=False, default=str))
        rows.append(f"""
<div class="tool-call">
  <div class="tool-call-head">
    <span class="turn-tag">turn {_esc(turn) if turn is not None else "?"}</span>
    <code class="tool-name">{_esc(name)}</code>
    {_ok_badge(ok)}
  </div>
  <div class="tool-args"><span class="k">args</span> <code>{args_line}</code></div>
  <div class="tool-summary">{_esc(_summarize_response(response))}</div>
  <details class="nested"><summary>full response</summary><pre>{_pretty_json(response)}</pre></details>
</div>
""".strip())
    return "\n".join(rows)


def _render_citations(
    tool_calls: list[dict[str, Any]], final: dict[str, Any]
) -> str:
    cited_card_ids = final.get("cited_card_ids") or []
    final_text = final.get("text") or ""
    verified_markers, unverified_markers = _reconcile_inline_citations(final_text, cited_card_ids)

    cite_tool_calls = [r for r in tool_calls if str(r.get("name", "")).startswith("cite_")]
    failed_cite_calls = [r for r in cite_tool_calls if "error" in (r.get("response") or {})]

    chips = "\n".join(_chip(cid, "card-id") for cid in cited_card_ids) or _not_recorded(
        "no cited card ids recorded"
    )

    verified_html = ""
    if verified_markers:
        verified_html = "<ul class=\"citation-list verified\">" + "".join(
            f'<li><code>[{_esc(m["tool"])}:{_esc(m["raw"])}]</code></li>' for m in verified_markers
        ) + "</ul>"
    elif cite_tool_calls and not failed_cite_calls:
        verified_html = "<p>Citations were made via explicit cite_* tool calls (see tool calls above); no inline citation markers required reconciliation.</p>"
    else:
        verified_html = f"<p>{_not_recorded('no verified inline citation markers found')}</p>"

    unverified_all = list(unverified_markers) + [
        {
            "tool": r.get("name"),
            "raw": _esc(json.dumps(r.get("arguments") or {}, ensure_ascii=False, default=str)),
            "reason": _summarize_response(r.get("response") or {}),
        }
        for r in failed_cite_calls
    ]
    if unverified_all:
        unverified_html = "<ul class=\"citation-list unverified\">" + "".join(
            f'<li><span class="raw"><code>[{_esc(m["tool"])}:{_esc(m["raw"])}]</code></span>'
            f'<span class="reason">{_esc(m["reason"])}</span></li>'
            for m in unverified_all
        ) + "</ul>"
    else:
        unverified_html = "<p>No unverified or rejected citation markers in this trace.</p>"

    return f"""
<div class="citations">
  <h4>Cited cards</h4>
  <div class="chips">{chips}</div>
  <h4>Verified inline citation markers</h4>
  {verified_html}
  <h4>Unverified / rejected markers</h4>
  {unverified_html}
</div>
""".strip()


def _render_proposals(tool_calls: list[dict[str, Any]]) -> str:
    proposal_calls = [
        r for r in tool_calls
        if str(r.get("name", "")).startswith(("propose_", "request_", "check_"))
    ]
    if not proposal_calls:
        return "<p>No proposals (propose_/request_/check_ tool calls) were generated in this trace.</p>"
    return _render_tool_calls(proposal_calls)


def _render_level2(records: list[dict[str, Any]], final: dict[str, Any]) -> str:
    tool_calls = _all(records, "tool_call")
    return f"""
<div class="level2">
  <h3>Tool calls</h3>
  {_render_tool_calls(tool_calls)}
  <h3>Citations</h3>
  {_render_citations(tool_calls, final)}
  <h3>Generated</h3>
  {_render_proposals(tool_calls)}
</div>
""".strip()


# --------------------------------------------------------------------------- #
# Level 3 — raw
# --------------------------------------------------------------------------- #


def _render_level3(records: list[dict[str, Any]]) -> str:
    if not records:
        return f"<p>{_not_recorded('no trace records found')}</p>"
    parts = []
    for i, record in enumerate(records, start=1):
        kind = record.get("record", "unknown")
        flag = "" if kind in _KNOWN_KINDS else ' <span class="badge unknown">unrecognized kind</span>'
        parts.append(
            f'<div class="raw-record"><h4>#{i} — {_esc(kind)}{flag}</h4>'
            f"<pre>{_pretty_json(record)}</pre></div>"
        )
    return "\n".join(parts)


# --------------------------------------------------------------------------- #
# Page assembly
# --------------------------------------------------------------------------- #

_CSS = """
:root {
  --bg: #ffffff;
  --bg-alt: #f5f6f8;
  --bg-raised: #ffffff;
  --fg: #1b1f24;
  --fg-muted: #5b6472;
  --border: #dde1e6;
  --accent: #2f6feb;
  --accent-bg: #eaf1ff;
  --ok: #1a7f37;
  --ok-bg: #e6f6ea;
  --fail: #b3261e;
  --fail-bg: #fdeceb;
  --code-bg: #f0f1f3;
  --shadow: rgba(15, 23, 42, 0.08);
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #14171c;
    --bg-alt: #1b1f26;
    --bg-raised: #1e232b;
    --fg: #e6e9ef;
    --fg-muted: #9aa3b1;
    --border: #2c313a;
    --accent: #7aa2ff;
    --accent-bg: #1e2a44;
    --ok: #5fd48a;
    --ok-bg: #163021;
    --fail: #ff8a80;
    --fail-bg: #3a1a18;
    --code-bg: #20242c;
    --shadow: rgba(0, 0, 0, 0.5);
  }
}
* { box-sizing: border-box; }
body {
  margin: 0;
  padding: 2rem 1.25rem 4rem;
  background: var(--bg);
  color: var(--fg);
  font: 15px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
}
main { max-width: 860px; margin: 0 auto; }
header.trace-header {
  border-bottom: 1px solid var(--border);
  padding-bottom: 1rem;
  margin-bottom: 1.5rem;
}
header.trace-header h1 { font-size: 1.15rem; margin: 0 0 0.4rem; color: var(--fg-muted); font-weight: 600; }
header.trace-header .question { font-size: 1.4rem; font-weight: 650; margin: 0.2rem 0; }
header.trace-header .trace-id { color: var(--fg-muted); font-size: 0.8rem; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
h2.level-title { font-size: 1rem; margin: 0; }
h3 { font-size: 0.92rem; margin: 1.1rem 0 0.5rem; color: var(--fg-muted); text-transform: uppercase; letter-spacing: 0.03em; }
h4 { font-size: 0.85rem; margin: 0.9rem 0 0.4rem; }
p { margin: 0.6rem 0; }
code, pre { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.82em; }
code { background: var(--code-bg); padding: 0.1em 0.35em; border-radius: 4px; }
pre {
  background: var(--code-bg);
  padding: 0.75rem 0.9rem;
  border-radius: 8px;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-word;
}
details.level {
  background: var(--bg-raised);
  border: 1px solid var(--border);
  border-radius: 10px;
  margin-bottom: 0.9rem;
  box-shadow: 0 1px 2px var(--shadow);
}
details.level > summary {
  cursor: pointer;
  padding: 0.85rem 1.1rem;
  list-style: none;
  display: flex;
  align-items: center;
  gap: 0.6rem;
  font-weight: 600;
}
details.level > summary::-webkit-details-marker { display: none; }
details.level > summary::before {
  content: "▸";
  display: inline-block;
  transition: transform 0.15s ease;
  color: var(--fg-muted);
}
details.level[open] > summary::before { transform: rotate(90deg); }
details.level .level-body { padding: 0 1.1rem 1.1rem; }
details.nested { margin-top: 0.4rem; }
details.nested > summary { cursor: pointer; color: var(--accent); font-size: 0.82em; }
.badges { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 0.75rem; }
.badge {
  display: inline-block;
  font-size: 0.72rem;
  font-weight: 600;
  padding: 0.2em 0.6em;
  border-radius: 999px;
  background: var(--bg-alt);
  color: var(--fg-muted);
  border: 1px solid var(--border);
}
.badge.head { background: var(--accent-bg); color: var(--accent); border-color: transparent; }
.badge.ok { background: var(--ok-bg); color: var(--ok); border-color: transparent; }
.badge.fail { background: var(--fail-bg); color: var(--fail); border-color: transparent; }
.badge.unknown { background: var(--fail-bg); color: var(--fail); border-color: transparent; }
.answer { margin: 0.6rem 0; }
.answer ul { padding-left: 1.3rem; }
.run-meta { color: var(--fg-muted); font-size: 0.82rem; margin-top: 0.9rem; }
.cite-marker {
  background: var(--accent-bg);
  color: var(--accent);
  border-radius: 4px;
  padding: 0 0.25em;
  font-size: 0.85em;
}
.section-lede { color: var(--fg-muted); font-size: 0.85rem; }
.kv { display: flex; gap: 0.5rem; padding: 0.25rem 0; border-bottom: 1px dashed var(--border); font-size: 0.88rem; }
.kv:last-child { border-bottom: none; }
.kv .k { color: var(--fg-muted); min-width: 9rem; flex-shrink: 0; }
.kv .v { word-break: break-word; }
.chain { margin: 0.5rem 0; line-height: 2.1; }
.chips { display: flex; flex-wrap: wrap; gap: 0.35rem; margin: 0.4rem 0 0.8rem; }
.chip {
  display: inline-block;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.78rem;
  padding: 0.15em 0.5em;
  border-radius: 6px;
  background: var(--bg-alt);
  border: 1px solid var(--border);
}
.chip.card-id { background: var(--accent-bg); color: var(--accent); border-color: transparent; }
.tool-call {
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0.6rem 0.75rem;
  margin-bottom: 0.6rem;
  background: var(--bg-alt);
}
.tool-call-head { display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap; }
.turn-tag { font-size: 0.72rem; color: var(--fg-muted); border: 1px solid var(--border); border-radius: 999px; padding: 0.05em 0.5em; }
.tool-name { font-weight: 600; }
.tool-args { margin-top: 0.4rem; font-size: 0.85rem; word-break: break-word; }
.tool-args .k { color: var(--fg-muted); margin-right: 0.3em; }
.tool-summary { margin-top: 0.3rem; font-size: 0.85rem; color: var(--fg-muted); }
.citation-list { list-style: none; padding: 0; margin: 0.3rem 0; }
.citation-list li { padding: 0.3rem 0; border-bottom: 1px dashed var(--border); font-size: 0.85rem; }
.citation-list li:last-child { border-bottom: none; }
.citation-list.unverified .raw code { text-decoration: line-through; color: var(--fail); background: var(--fail-bg); }
.citation-list.unverified .reason { display: block; color: var(--fg-muted); font-size: 0.8em; margin-top: 0.15rem; }
.raw-record { margin-bottom: 0.9rem; }
.raw-record h4 { color: var(--fg-muted); font-weight: 600; }
.not-recorded { color: var(--fg-muted); font-style: italic; }
footer { margin-top: 2rem; color: var(--fg-muted); font-size: 0.78rem; }
"""


def _render_html(records: list[dict[str, Any]], trace_path: Path) -> str:
    meta = _first(records, "meta")
    final = _first(records, "final")

    trace_id = meta.get("trace_id") or trace_path.stem
    question = meta.get("question")

    level0 = _render_level0(records, meta, final)
    level1 = _render_level1(records, meta)
    level2 = _render_level2(records, final)
    level3 = _render_level3(records)

    title = f"Trace {_esc(trace_id)}"

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>{_CSS}</style>
</head>
<body>
<main>
  <header class="trace-header">
    <h1>Prime Radiant &mdash; trace viewer v0</h1>
    <div class="question">{_esc(question) if question else _not_recorded("no question recorded")}</div>
    <div class="trace-id">trace {_esc(trace_id)} &middot; source: {_esc(trace_path.name)}</div>
  </header>

  <details class="level" open>
    <summary><h2 class="level-title">The pronouncement</h2></summary>
    <div class="level-body">{level0}</div>
  </details>

  <details class="level">
    <summary><h2 class="level-title">The path</h2></summary>
    <div class="level-body">{level1}</div>
  </details>

  <details class="level">
    <summary><h2 class="level-title">The material</h2></summary>
    <div class="level-body">{level2}</div>
  </details>

  <details class="level">
    <summary><h2 class="level-title">Raw</h2></summary>
    <div class="level-body">{level3}</div>
  </details>

  <footer>Rendered by scripts/trace_viewer.py &mdash; docs/PLAN_TRUNK_AND_HEADS.md &sect;17</footer>
</main>
</body>
</html>
"""


# --------------------------------------------------------------------------- #
# Public API + CLI
# --------------------------------------------------------------------------- #


def render_trace(trace_path: str | Path) -> str:
    """Render a trunk-API trace JSONL to a self-contained HTML string."""
    path = Path(trace_path)
    records = _load_records(path)
    return _render_html(records, path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Render a trunk-API trace JSONL into a self-contained "
            "stepped-disclosure HTML page (docs/PLAN_TRUNK_AND_HEADS.md §17)."
        )
    )
    parser.add_argument("trace", type=Path, help="path to a trace .jsonl file")
    parser.add_argument(
        "-o", "--output", type=Path, default=None,
        help="output HTML path (default: alongside the input, .html extension)",
    )
    args = parser.parse_args(argv)

    html_text = render_trace(args.trace)
    out_path = args.output or args.trace.with_suffix(".html")
    out_path.write_text(html_text, encoding="utf-8")
    print(f"wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
