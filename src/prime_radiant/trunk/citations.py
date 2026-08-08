"""Inline-citation extraction + symbolic verification (trunk invariant 2).

Gemma reliably *names* its sources but does so as inline text markers —
``[cite_machine:machine:dutch-republic-1581]``,
``[cite_coupling:machine:a, machine:b, chartered]`` — rather than by calling
the ``cite_*`` tools (observed on the first live CLI smoke, 2026-08-08).
Instead of fighting the model's tool-call discipline, the trunk treats the
markers as *claims* and verifies them symbolically against the KG: a marker
only counts as a citation when every id it references resolves in the DB.
Unverifiable markers are reported, never silently kept — an answer's
citation list must be exactly the subset the KG can vouch for.

This composes with, and does not replace, the ``cite_*`` tool path: tool-call
citations remain first-class; verified inline markers are merged in.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

#: ``[cite_machine:…]``, ``[cite_coupling:…]``, and the function-call variant
#: ``[cite_coupling(src="…", dst="…", kind="…")]`` — Gemma alternates between
#: the two shapes run to run.
_MARKER_RE = re.compile(r"\[(cite_[a-z_]+)\s*[:(]\s*([^\]]+?)\)?\]")

#: Id-shaped tokens inside a marker payload. Prefixes per the KG's uri scheme.
_ID_RE = re.compile(
    r"\b((?:machine|place|path|instance|snapshot|coupling|cross_era)"
    r":[A-Za-z0-9][A-Za-z0-9_./-]*)"
)

#: Prefixes that name graph *edges* (verified against ``edges.edge_id``);
#: everything else names a node (verified against ``nodes.uri``).
_EDGE_PREFIXES = ("coupling:", "cross_era:")


@dataclass
class InlineCitation:
    """One ``[cite_*:…]`` marker as found in the answer text."""

    tool: str
    raw: str
    ids: list[str] = field(default_factory=list)
    verified: bool = False
    reason: str | None = None


@dataclass
class InlineCitationReport:
    citations: list[InlineCitation] = field(default_factory=list)

    @property
    def verified(self) -> list[InlineCitation]:
        return [c for c in self.citations if c.verified]

    @property
    def unverified(self) -> list[InlineCitation]:
        return [c for c in self.citations if not c.verified]

    @property
    def verified_card_ids(self) -> list[str]:
        """Node ids (not edge ids) from verified markers, deduped, ordered."""
        seen: dict[str, None] = {}
        for c in self.verified:
            for i in c.ids:
                if not i.startswith(_EDGE_PREFIXES):
                    seen.setdefault(i, None)
        return list(seen)

    def sidecar_entry(self) -> dict[str, Any]:
        return {
            "verified": [
                {"tool": c.tool, "ids": c.ids} for c in self.verified
            ],
            "unverified": [
                {"tool": c.tool, "raw": c.raw, "reason": c.reason}
                for c in self.unverified
            ],
        }


#: A bare marker carries no payload at all: ``[cite_machine]``.
_BARE_MARKER_RE = re.compile(r"\[(cite_[a-z_]+)\]")

#: How far back a bare marker may look for the ids it implicitly cites.
_LOOKBEHIND_CHARS = 400


def _lookbehind_ids(text: str, end: int, tool: str) -> list[str]:
    """Ids a bare marker implicitly cites: the nearest preceding id(s).

    Gemma sometimes writes ``(`machine:x`): … [cite_machine]`` — the id in
    prose, the marker bare. Scan the window back to the previous marker (or
    ``_LOOKBEHIND_CHARS``, whichever is nearer) and take the last id for
    ``cite_machine``-shaped tools, the last two for ``cite_coupling``. A
    wrong association can only *fail* verification downstream — it can never
    fabricate a citation the KG would not vouch for.
    """
    start = max(0, end - _LOOKBEHIND_CHARS)
    window = text[start:end]
    prior = window.rfind("]")
    if prior != -1:
        window = window[prior + 1 :]
    ids = _ID_RE.findall(window)
    if not ids:
        return []
    return ids[-2:] if tool == "cite_coupling" else ids[-1:]


def extract_inline_citations(text: str) -> list[InlineCitation]:
    """Pull every ``[cite_*…]`` marker out of ``text`` (no DB access)."""
    text = text or ""
    found: list[tuple[int, InlineCitation]] = []
    spans: list[tuple[int, int]] = []
    for m in _MARKER_RE.finditer(text):
        payload = m.group(2).strip()
        found.append(
            (
                m.start(),
                InlineCitation(
                    tool=m.group(1), raw=payload, ids=_ID_RE.findall(payload)
                ),
            )
        )
        spans.append(m.span())
    for m in _BARE_MARKER_RE.finditer(text):
        if any(s <= m.start() < e for s, e in spans):
            continue
        ids = _lookbehind_ids(text, m.start(), m.group(1))
        found.append(
            (m.start(), InlineCitation(tool=m.group(1), raw="", ids=ids))
        )
    found.sort(key=lambda pair: pair[0])
    return [c for _, c in found]


def _node_exists(conn: Any, uri: str) -> bool:
    row = conn.execute("SELECT 1 FROM nodes WHERE uri = ? LIMIT 1", [uri]).fetchone()
    return row is not None


def _edge_exists(conn: Any, edge_id: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM edges WHERE edge_id = ? LIMIT 1", [edge_id]
    ).fetchone()
    return row is not None


def _pair_coupled(conn: Any, a: str, b: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM edges WHERE (src = ? AND dst = ?) OR (src = ? AND dst = ?) "
        "LIMIT 1",
        [a, b, b, a],
    ).fetchone()
    return row is not None


def verify_inline_citations(text: str, conn: Any) -> InlineCitationReport:
    """Extract markers from ``text`` and verify each against the KG.

    Verification rules:

    - every node-id in the marker must exist in ``nodes.uri``;
    - every edge-id (``coupling:``/``cross_era:``) must exist in
      ``edges.edge_id``;
    - a ``cite_coupling`` marker naming two nodes and no edge-id must have
      *some* edge between them (either direction, any predicate — the
      predicate token in the marker is model prose, not a key);
    - a marker with no id-shaped tokens at all is unverifiable.
    """
    report = InlineCitationReport(citations=extract_inline_citations(text))
    for c in report.citations:
        if not c.ids:
            c.reason = "no id-shaped tokens in marker"
            continue
        missing = []
        for i in c.ids:
            ok = (
                _edge_exists(conn, i)
                if i.startswith(_EDGE_PREFIXES)
                else _node_exists(conn, i)
            )
            if not ok:
                missing.append(i)
        if missing:
            c.reason = f"unknown id(s): {', '.join(missing)}"
            continue
        node_ids = [i for i in c.ids if not i.startswith(_EDGE_PREFIXES)]
        edge_ids = [i for i in c.ids if i.startswith(_EDGE_PREFIXES)]
        if c.tool == "cite_coupling" and len(node_ids) >= 2 and not edge_ids:
            if not _pair_coupled(conn, node_ids[0], node_ids[1]):
                c.reason = (
                    f"no edge between {node_ids[0]} and {node_ids[1]} in the KG"
                )
                continue
        c.verified = True
    return report


__all__ = [
    "InlineCitation",
    "InlineCitationReport",
    "extract_inline_citations",
    "verify_inline_citations",
]
