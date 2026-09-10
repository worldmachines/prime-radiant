"""Style-preserving insertion of keys into a card's citation mappings.

PyYAML cannot re-serialise the corpus faithfully — the cards mix block and
flow citations, zero- and two-indent lists, comments, folded scalars — so the
backfill never round-trips a document through the emitter. Instead it uses
``yaml.compose`` for the *parsed* structure (which mapping is a citation, is
it flow or block, what column are its keys at, where does its last value end)
and splices text at those character offsets. The decision "flow or block" is
read from the node, never inferred from indentation.

After editing, :func:`only_added_keys` re-parses both texts and proves the
only difference is the added keys.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterator

import yaml

PROVENANCE_KEYS = ("url", "oldid", "doi", "archive_url", "retrieved", "quoted_span", "snapshot_sha256")


@dataclass
class CitationNode:
    """One citation mapping located in the source text."""

    start: int                 # char offset of the mapping's first token
    end: int                   # char offset just past the mapping (flow: past '}')
    flow: bool
    indent: int                # column of the first key (block style)
    last_value_end: int        # char offset just past the last value's scalar
    line: int                  # 0-based line of the mapping start
    path: tuple[Any, ...]      # e.g. ("state_variables", 3, "sources", 0)
    data: dict[str, Any]       # scalar key → raw string value (as written)

    @property
    def keys(self) -> list[str]:
        return list(self.data)


def _scalar_map(node: yaml.MappingNode) -> dict[str, Any] | None:
    out: dict[str, Any] = {}
    for k, v in node.value:
        if not isinstance(k, yaml.ScalarNode):
            return None
        out[k.value] = v.value if isinstance(v, yaml.ScalarNode) else v
    return out


def _walk(node: yaml.Node, under_sources: bool, path: tuple) -> Iterator[CitationNode]:
    if isinstance(node, yaml.MappingNode):
        m = _scalar_map(node)
        if under_sources and m is not None and "author" in m and "work" in m:
            first_key = node.value[0][0]
            last_val = node.value[-1][1]
            yield CitationNode(
                start=node.start_mark.index,
                end=node.end_mark.index,
                flow=bool(node.flow_style),
                indent=first_key.start_mark.column,
                last_value_end=last_val.end_mark.index,
                line=node.start_mark.line,
                path=path,
                data={k: (v if isinstance(v, str) else None) for k, v in m.items()},
            )
            return
        for k, v in node.value:
            key = k.value if isinstance(k, yaml.ScalarNode) else "?"
            yield from _walk(v, key == "sources", path + (key,))
    elif isinstance(node, yaml.SequenceNode):
        for i, it in enumerate(node.value):
            yield from _walk(it, under_sources, path + (i,))


def find_citation_nodes(text: str) -> list[CitationNode]:
    """Every ``sources[]`` mapping (anywhere in the document) with author + work."""
    root = yaml.compose(text)
    if root is None:
        return []
    return list(_walk(root, False, ()))


# --------------------------------------------------------------------------- #
# Rendering + insertion                                                       #
# --------------------------------------------------------------------------- #


def render_scalar(value: Any) -> str:
    """YAML scalar text for an inserted value: ints/floats bare, strings quoted."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, float):
        return repr(value)
    if value is None:
        return "null"
    s = str(value)
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _block_insert_offset(text: str, node: CitationNode) -> int:
    """Offset at which a new ``key: value`` line goes after the last value."""
    pos = node.last_value_end
    if pos >= len(text):
        return len(text)
    if text[pos] == "\n":
        return pos + 1
    if pos > 0 and text[pos - 1] == "\n":      # folded/literal scalars end at next line start
        return pos
    nl = text.find("\n", pos)
    return len(text) if nl < 0 else nl + 1


def insert_fields(text: str, node: CitationNode, fields: dict[str, Any]) -> str:
    """Return ``text`` with ``fields`` added to this citation, style preserved.

    Keys the citation already has are left untouched (never overwritten).
    """
    new = {k: v for k, v in fields.items() if k not in node.data and v is not None}
    if not new:
        return text
    if node.flow:
        close = node.end - 1
        if text[close] != "}":
            raise ValueError(f"flow citation at line {node.line + 1} does not end with '}}'")
        body = text[node.start:close].rstrip()
        sep = " " if body.endswith(",") else ", "
        chunk = sep + ", ".join(f"{k}: {render_scalar(v)}" for k, v in new.items())
        # keep any whitespace that sat before '}' after our chunk
        return text[:node.start] + body + chunk + text[node.start + len(body):]
    pad = " " * node.indent
    lines = "".join(f"{pad}{k}: {render_scalar(v)}\n" for k, v in new.items())
    at = _block_insert_offset(text, node)
    if at == len(text) and not text.endswith("\n"):
        lines = "\n" + lines
    return text[:at] + lines + text[at:]


def apply_insertions(text: str, edits: list[tuple[CitationNode, dict[str, Any]]]) -> str:
    """Apply many insertions; later offsets first so earlier ones stay valid."""
    for node, fields in sorted(edits, key=lambda e: e[0].start, reverse=True):
        text = insert_fields(text, node, fields)
    return text


# --------------------------------------------------------------------------- #
# Proof that nothing else changed                                             #
# --------------------------------------------------------------------------- #


def only_added_keys(before: Any, after: Any, allowed: tuple[str, ...] = PROVENANCE_KEYS,
                    _path: str = "$") -> list[str]:
    """Differences between two parsed documents other than added ``allowed`` keys
    inside citation mappings. Empty list ⇒ the edit was purely additive."""
    problems: list[str] = []
    if isinstance(before, dict) and isinstance(after, dict):
        is_citation = "author" in before and "work" in before
        for k in before:
            if k not in after:
                problems.append(f"{_path}.{k}: removed")
            else:
                problems.extend(only_added_keys(before[k], after[k], allowed, f"{_path}.{k}"))
        for k in after:
            if k not in before:
                if not (is_citation and k in allowed):
                    problems.append(f"{_path}.{k}: unexpected added key")
    elif isinstance(before, list) and isinstance(after, list):
        if len(before) != len(after):
            problems.append(f"{_path}: length {len(before)} → {len(after)}")
        for i, (b, a) in enumerate(zip(before, after)):
            problems.extend(only_added_keys(b, a, allowed, f"{_path}[{i}]"))
    else:
        if before != after:
            problems.append(f"{_path}: {before!r} → {after!r}")
    return problems
