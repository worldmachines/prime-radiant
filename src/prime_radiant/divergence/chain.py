"""Tamper-evident append-only JSONL chains — the Divergence Ledger's substrate.

Plan §8 (`docs/PLAN_TRUNK_AND_HEADS.md`): the ledger is *append-only*, and "the
commit is the tamper-evidence anchor". A git commit anchors the file only at
commit time, which leaves a gap: everything written since the last commit is
unprotected, and a rewrite of history plus a force-push takes the anchor with
it. So the lines defend themselves too.

The chain
---------
Every record carries three reserved fields:

``seq``
    1-based position. Contiguity is checked, so a *deleted* line is visible
    even though deletion leaves no other trace.
``record_hash``
    SHA-256 over the canonical JSON of the record with ``record_hash``
    removed. Editing any field of any line — including the last — breaks it.
``prev_hash``
    The previous record's ``record_hash``; :data:`GENESIS_HASH` for the first.
    Reordering, splicing or truncating from the middle breaks this.

The two together are what make the chain *evident* rather than merely ordered:
``record_hash`` catches edits within a line, ``prev_hash`` + ``seq`` catch edits
to the set of lines. Neither prevents a determined rewrite of the whole file —
that is what the git commit is for — but a rewrite must then be total and
therefore obvious in the diff.

Canonical JSON is ``sort_keys=True`` with tight separators, UTF-8 encoded: key
order and whitespace must not change a hash, or replaying a record through a
different serializer would look like tampering.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator, Mapping

#: ``prev_hash`` of the first record in a chain.
GENESIS_HASH = "0" * 64

#: Fields the chain owns. Callers may not set them; they are stripped and
#: recomputed on append so a payload can be re-sealed without carrying stale
#: linkage from wherever it was read.
CHAIN_FIELDS = ("seq", "prev_hash", "record_hash")

_HASH_FIELD = "record_hash"


class ChainError(RuntimeError):
    """Raised when a chain file cannot be read or extended."""


def canonical_json(obj: Any) -> str:
    """Stable JSON: sorted keys, no incidental whitespace, non-ASCII intact."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_hex(text: str) -> str:
    """SHA-256 of ``text`` as UTF-8, hex-encoded."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def content_hash(payload: Any) -> str:
    """Canonical-JSON SHA-256 of arbitrary content (the sealed output+sidecar)."""
    return sha256_hex(canonical_json(payload))


def compute_record_hash(record: Mapping[str, Any]) -> str:
    """The record's own hash: everything in it except the hash field."""
    body = {k: v for k, v in record.items() if k != _HASH_FIELD}
    return sha256_hex(canonical_json(body))


@dataclass(frozen=True)
class ChainTip:
    """Where a chain currently ends."""

    seq: int
    record_hash: str

    @classmethod
    def genesis(cls) -> ChainTip:
        return cls(seq=0, record_hash=GENESIS_HASH)


@dataclass(frozen=True)
class ChainReport:
    """Result of :func:`verify_chain`."""

    ok: bool
    count: int
    path: str
    first_bad_line: int | None = None
    reason: str | None = None

    def __bool__(self) -> bool:  # pragma: no cover - convenience only
        return self.ok


def iter_lines(path: Path | str) -> Iterator[tuple[int, str]]:
    """Yield ``(1-based line number, text)`` for non-blank lines."""
    p = Path(path)
    if not p.is_file():
        return
    with p.open("r", encoding="utf-8") as handle:
        for lineno, raw in enumerate(handle, start=1):
            text = raw.strip()
            if text:
                yield lineno, text


def load_records(path: Path | str) -> list[dict[str, Any]]:
    """Every record in the chain, in file order. Missing file → ``[]``."""
    records: list[dict[str, Any]] = []
    for lineno, text in iter_lines(path):
        try:
            obj = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ChainError(f"{path}:{lineno}: not valid JSON ({exc})") from exc
        if not isinstance(obj, dict):
            raise ChainError(f"{path}:{lineno}: record is not a JSON object")
        records.append(obj)
    return records


def read_tip(path: Path | str) -> ChainTip:
    """The chain's current tip, or genesis for a missing/empty file.

    Reads the file rather than trusting a cached tip: two processes appending
    to the same ledger must not silently fork it, and a mismatched ``seq``
    surfaces in :func:`verify_chain` immediately.
    """
    last: dict[str, Any] | None = None
    for _lineno, text in iter_lines(path):
        try:
            obj = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ChainError(f"{path}: tail is not valid JSON ({exc})") from exc
        if isinstance(obj, dict):
            last = obj
    if last is None:
        return ChainTip.genesis()
    try:
        return ChainTip(seq=int(last["seq"]), record_hash=str(last[_HASH_FIELD]))
    except (KeyError, TypeError, ValueError) as exc:
        raise ChainError(f"{path}: tail record is missing chain fields") from exc


def link_record(payload: Mapping[str, Any], tip: ChainTip) -> dict[str, Any]:
    """Attach chain fields to ``payload``. Pure — writes nothing."""
    body = {k: v for k, v in payload.items() if k not in CHAIN_FIELDS}
    linked: dict[str, Any] = {
        **body,
        "seq": tip.seq + 1,
        "prev_hash": tip.record_hash,
    }
    linked[_HASH_FIELD] = compute_record_hash(linked)
    return linked


def append_record(path: Path | str, payload: Mapping[str, Any]) -> dict[str, Any]:
    """Link ``payload`` onto the chain at ``path`` and append it.

    One ``write`` of one line in ``"a"`` mode: the file is only ever extended,
    never rewritten, so a crash mid-run can lose a record but cannot corrupt
    one that is already there.
    """
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    record = link_record(payload, read_tip(p))
    with p.open("a", encoding="utf-8") as handle:
        handle.write(canonical_json(record) + "\n")
    return record


def verify_chain(path: Path | str) -> ChainReport:
    """Walk the chain and report the first break, if any.

    Detects: malformed lines, missing chain fields, altered record content
    (``record_hash`` mismatch), removed/reordered/spliced lines (``prev_hash``
    or ``seq`` mismatch).
    """
    p = Path(path)
    expected_prev = GENESIS_HASH
    expected_seq = 1
    count = 0

    for lineno, text in iter_lines(p):
        try:
            record = json.loads(text)
        except json.JSONDecodeError:
            return ChainReport(False, count, str(p), lineno, "line is not valid JSON")
        if not isinstance(record, dict):
            return ChainReport(
                False, count, str(p), lineno, "record is not a JSON object"
            )
        missing = [f for f in CHAIN_FIELDS if f not in record]
        if missing:
            return ChainReport(
                False, count, str(p), lineno, f"missing chain fields: {missing}"
            )
        if record["seq"] != expected_seq:
            return ChainReport(
                False,
                count,
                str(p),
                lineno,
                f"seq is {record['seq']}, expected {expected_seq} "
                "(a record was removed, reordered or inserted)",
            )
        if record["prev_hash"] != expected_prev:
            return ChainReport(
                False,
                count,
                str(p),
                lineno,
                "prev_hash does not match the preceding record "
                "(the chain was spliced)",
            )
        recomputed = compute_record_hash(record)
        if recomputed != record[_HASH_FIELD]:
            return ChainReport(
                False,
                count,
                str(p),
                lineno,
                "record_hash does not match the record's content "
                "(this line was altered after sealing)",
            )
        expected_prev = str(record[_HASH_FIELD])
        expected_seq += 1
        count += 1

    return ChainReport(True, count, str(p))


__all__ = [
    "CHAIN_FIELDS",
    "GENESIS_HASH",
    "ChainError",
    "ChainReport",
    "ChainTip",
    "append_record",
    "canonical_json",
    "compute_record_hash",
    "content_hash",
    "iter_lines",
    "link_record",
    "load_records",
    "read_tip",
    "sha256_hex",
    "verify_chain",
]
