"""Reading a structured block back out of a model's prose.

Several heads ask the model for *prose, then one JSON block* — the prophecy
head's ``PROPHECY SIDECAR``, the panel synthesist's ``PANEL SIDECAR``. Models
comply loosely: the block arrives fenced or bare, sometimes with prose after
it, sometimes with a trailing comma. The parsing rules are identical whichever
head asked, so they live here rather than being written twice.

Two functions, both pure:

:func:`balanced_object`
    the JSON object starting at one ``{``, brace-balanced and string-aware.
:func:`parse_tagged_block`
    split ``text`` into ``(parsed, prose, reason)`` given a marker regex and a
    key that identifies the block.

``reason`` is ``None`` on success and names the failure otherwise — an
unparsed block is a fact about the run, recorded, never guessed at.
"""

from __future__ import annotations

import json
import re
from typing import Any, Pattern

#: A fenced ``` ```json {…} ``` ``` block.
FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)


def balanced_object(text: str, start: int) -> str | None:
    """The JSON object starting at ``text[start] == '{'``, brace-balanced.

    String-aware, so a ``{`` or ``}`` inside a quoted value does not shift the
    depth and an escaped quote does not end the string.
    """
    depth = 0
    in_string = False
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start : index + 1]
    return None


def candidate_blocks(text: str, *, must_contain: str) -> list[tuple[int, str]]:
    """``(start offset, JSON text)`` for every plausible block in ``text``.

    Fenced blocks always count; bare ones count when they carry
    ``must_contain``, the key that identifies this head's block rather than
    some other JSON the model happened to print.
    """
    out: list[tuple[int, str]] = [
        (m.start(), m.group(1)) for m in FENCE_RE.finditer(text)
    ]
    for match in re.finditer(r"\{", text):
        block = balanced_object(text, match.start())
        if block and must_contain in block:
            out.append((match.start(), block))
    return out


def loads_lenient(block: str) -> Any:
    """``json.loads``, forgiving trailing commas. Returns ``None`` on failure.

    A trailing comma is the one malformation worth forgiving: it is a
    formatting slip, not a different claim.
    """
    try:
        return json.loads(block)
    except json.JSONDecodeError:
        try:
            return json.loads(re.sub(r",(\s*[}\]])", r"\1", block))
        except json.JSONDecodeError:
            return None


def parse_tagged_block(
    text: str,
    *,
    marker: Pattern[str],
    must_contain: str,
    missing_reason: str,
) -> tuple[dict[str, Any] | None, str, str | None]:
    """Split model output into ``(block, prose, reason)``.

    The last parseable candidate wins — a model that restates its block puts
    the final version last — and the prose is everything before the marker
    (or before the block itself when the marker is missing).
    """
    text = text or ""
    candidates = candidate_blocks(text, must_contain=must_contain)
    if not candidates:
        return None, text.strip(), missing_reason

    for start, block in reversed(candidates):
        parsed = loads_lenient(block)
        if not isinstance(parsed, dict):
            continue
        found = None
        for match in marker.finditer(text[:start]):
            found = match
        cut = found.start() if found else start
        return parsed, text[:cut].strip(), None

    return None, text.strip(), "the block was not valid JSON"


__all__ = [
    "FENCE_RE",
    "balanced_object",
    "candidate_blocks",
    "loads_lenient",
    "parse_tagged_block",
]
