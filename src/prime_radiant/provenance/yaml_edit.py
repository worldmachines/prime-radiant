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

from dataclasses import dataclass, field
from typing import Any, Callable, Iterator

import yaml

PROVENANCE_KEYS = ("url", "oldid", "doi", "archive_url", "retrieved", "quoted_span", "snapshot_sha256")


@dataclass
class CitationNode:
    """One located mapping in the source text.

    Named for its first use (a ``sources[]`` citation) but the geometry is
    generic: any block or flow mapping whose keys are scalars can be located
    this way and edited in place. :func:`find_mapping_nodes` locates mappings
    by an arbitrary predicate; :func:`find_state_variable_nodes` is the second
    caller (the §9.2 ``unit`` → ``note`` migration).
    """

    start: int                 # char offset of the mapping's first token
    end: int                   # char offset just past the mapping (flow: past '}')
    flow: bool
    indent: int                # column of the first key (block style)
    last_value_end: int        # char offset just past the last value's scalar
    line: int                  # 0-based line of the mapping start
    path: tuple[Any, ...]      # e.g. ("state_variables", 3, "sources", 0)
    data: dict[str, Any]       # scalar key → raw string value (as written)
    #: key → (start, end) char offsets of that key's *scalar* value, quotes
    #: included. Non-scalar values (lists, nested mappings) are absent.
    value_spans: dict[str, tuple[int, int]] = field(default_factory=dict)

    @property
    def keys(self) -> list[str]:
        return list(self.data)


#: ``(keys, path) -> bool``. ``path`` is the tuple of mapping keys and sequence
#: indices from the document root down to (but excluding) the mapping itself.
NodePredicate = Callable[[set[str], tuple[Any, ...]], bool]


def _scalar_map(node: yaml.MappingNode) -> dict[str, Any] | None:
    out: dict[str, Any] = {}
    for k, v in node.value:
        if not isinstance(k, yaml.ScalarNode):
            return None
        out[k.value] = v.value if isinstance(v, yaml.ScalarNode) else v
    return out


def _make_node(node: yaml.MappingNode, path: tuple, m: dict[str, Any]) -> CitationNode:
    first_key = node.value[0][0]
    last_val = node.value[-1][1]
    return CitationNode(
        start=node.start_mark.index,
        end=node.end_mark.index,
        flow=bool(node.flow_style),
        indent=first_key.start_mark.column,
        last_value_end=last_val.end_mark.index,
        line=node.start_mark.line,
        path=path,
        data={k: (v if isinstance(v, str) else None) for k, v in m.items()},
        value_spans={
            k.value: (v.start_mark.index, v.end_mark.index)
            for k, v in node.value
            if isinstance(k, yaml.ScalarNode) and isinstance(v, yaml.ScalarNode)
        },
    )


def _walk(node: yaml.Node, path: tuple, predicate) -> Iterator[CitationNode]:
    if isinstance(node, yaml.MappingNode):
        m = _scalar_map(node)
        if m is not None and predicate(set(m), path):
            yield _make_node(node, path, m)
            return
        for k, v in node.value:
            key = k.value if isinstance(k, yaml.ScalarNode) else "?"
            yield from _walk(v, path + (key,), predicate)
    elif isinstance(node, yaml.SequenceNode):
        for i, it in enumerate(node.value):
            yield from _walk(it, path + (i,), predicate)


def find_mapping_nodes(text: str, predicate) -> list[CitationNode]:
    """Every mapping in ``text`` matching ``predicate(keys, path)``.

    Matching mappings are not descended into, so a predicate that matches an
    outer mapping hides the mappings nested inside it.
    """
    root = yaml.compose(text)
    if root is None:
        return []
    return list(_walk(root, (), predicate))


def _under(path: tuple, key: str) -> bool:
    """True if this mapping sits directly under ``key`` (as a value or a list item)."""
    return bool(path) and (path[-1] == key or (len(path) > 1 and path[-2] == key))


def _is_citation(keys: set, path: tuple) -> bool:
    return _under(path, "sources") and "author" in keys and "work" in keys


def _is_state_variable(keys: set, path: tuple) -> bool:
    # `state_variables` is the only list of StateVariable in the schema (on
    # `Machine` and on `MachineSnapshot`); `name` + `wave_source` are both
    # required on the model, so the pair identifies an entry unambiguously.
    return _under(path, "state_variables") and "name" in keys and "wave_source" in keys


def find_citation_nodes(text: str) -> list[CitationNode]:
    """Every ``sources[]`` mapping (anywhere in the document) with author + work."""
    return find_mapping_nodes(text, _is_citation)


def find_state_variable_nodes(text: str) -> list[CitationNode]:
    """Every ``state_variables[]`` entry, card-level and inside `phase_snapshots`."""
    return find_mapping_nodes(text, _is_state_variable)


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
    s = s.replace("\\", "\\\\").replace('"', '\\"')
    # A raw newline inside a double-quoted scalar is legal YAML but re-folds on
    # the next read; escape it so the value survives a round trip verbatim.
    s = s.replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    return '"' + s + '"'


def replace_scalar(text: str, node: CitationNode, key: str, rendered: str) -> str:
    """Return ``text`` with this mapping's ``key`` value replaced by ``rendered``.

    ``rendered`` is substituted as written — YAML text, not a Python value — so
    the caller decides plain vs quoted. The span replaced is the value scalar
    only (quotes included), so the key, the indentation, the comments and every
    other key of the mapping are untouched.
    """
    try:
        start, end = node.value_spans[key]
    except KeyError:  # pragma: no cover — caller checks membership first
        raise KeyError(f"mapping at line {node.line + 1} has no scalar value for '{key}'") from None
    return text[:start] + rendered + text[end:]


def _block_insert_offset(text: str, node: CitationNode, after: str | None = None) -> int:
    """Offset at which a new ``key: value`` line goes.

    Default: after the mapping's last value. With ``after``, on the line
    following that key's own value instead — so a field inserted next to the
    one it explains stays next to it.
    """
    pos = node.last_value_end if after is None else node.value_spans[after][1]
    if pos >= len(text):
        return len(text)
    if text[pos] == "\n":
        return pos + 1
    if pos > 0 and text[pos - 1] == "\n":      # folded/literal scalars end at next line start
        return pos
    nl = text.find("\n", pos)
    return len(text) if nl < 0 else nl + 1


def insert_fields(text: str, node: CitationNode, fields: dict[str, Any],
                  after: str | None = None) -> str:
    """Return ``text`` with ``fields`` added to this mapping, style preserved.

    Keys the mapping already has are left untouched (never overwritten). By
    default the new keys go last; pass ``after`` (a key with a scalar value) to
    put them immediately after that key instead.
    """
    new = {k: v for k, v in fields.items() if k not in node.data and v is not None}
    if not new:
        return text
    if after is not None and after not in node.value_spans:
        raise KeyError(f"mapping at line {node.line + 1} has no scalar value for '{after}'")
    if node.flow:
        if after is not None:
            at = node.value_spans[after][1]
            chunk = "".join(f", {k}: {render_scalar(v)}" for k, v in new.items())
            return text[:at] + chunk + text[at:]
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
    at = _block_insert_offset(text, node, after)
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
