"""The content-addressed snapshot store.

Layout (``data/02_intermediate/source_snapshots/`` by default)::

    <sha256>.txt     plain-text body (the thing quoted_span is checked against)
    <sha256>.json    sidecar: url, resolved_url, oldid|doi, retrieved, fetch_status,
                     content_type, text_length, plus title/lang/source_kind
    index.jsonl      one sidecar per line, so lookups never scan the directory

The sha256 is over the UTF-8 bytes of the ``.txt`` body, so a body can always
be re-verified against its own name, and a re-fetch of the same ``oldid``
with the same extractor lands on the same address.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterator, Optional

from prime_radiant.provenance.text import EXTRACTOR_VERSION, sha256_text

REPO_ROOT = Path(__file__).resolve().parents[3]  # src/prime_radiant/provenance/store.py → repo root
DEFAULT_STORE_ROOT = REPO_ROOT / "data" / "02_intermediate" / "source_snapshots"
INDEX_NAME = "index.jsonl"


@dataclass
class SnapshotMeta:
    """The sidecar record. ``sha256`` is the primary key."""

    sha256: str
    url: Optional[str]
    resolved_url: Optional[str]
    retrieved: str                      # ISO date
    fetch_status: Any                   # HTTP status int, or a short string for API paths
    content_type: Optional[str]
    text_length: int
    oldid: Optional[int] = None
    doi: Optional[str] = None
    title: Optional[str] = None
    resolved_title: Optional[str] = None
    lang: Optional[str] = None
    source_kind: str = "url"            # wikipedia | url | doi | fixture
    extractor_version: str = EXTRACTOR_VERSION
    extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        if not d["extra"]:
            d.pop("extra")
        return d

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "SnapshotMeta":
        known = {f for f in cls.__dataclass_fields__}
        kwargs = {k: v for k, v in d.items() if k in known}
        kwargs.setdefault("extra", {})
        for k, v in d.items():
            if k not in known:
                kwargs["extra"][k] = v
        return cls(**kwargs)


class SnapshotStore:
    """Read/write access to one snapshot directory. Cheap to construct."""

    def __init__(self, root: Path | str | None = None) -> None:
        self.root = Path(root) if root is not None else DEFAULT_STORE_ROOT
        self._index: dict[str, SnapshotMeta] | None = None

    # -- paths ------------------------------------------------------------ #
    @property
    def index_path(self) -> Path:
        return self.root / INDEX_NAME

    def text_path(self, sha256: str) -> Path:
        return self.root / f"{sha256}.txt"

    def meta_path(self, sha256: str) -> Path:
        return self.root / f"{sha256}.json"

    # -- index ------------------------------------------------------------ #
    def index(self) -> dict[str, SnapshotMeta]:
        """The index, loaded lazily from ``index.jsonl`` and cached."""
        if self._index is None:
            idx: dict[str, SnapshotMeta] = {}
            if self.index_path.exists():
                with self.index_path.open("r", encoding="utf-8") as fh:
                    for line in fh:
                        line = line.strip()
                        if not line:
                            continue
                        m = SnapshotMeta.from_dict(json.loads(line))
                        idx[m.sha256] = m
            self._index = idx
        return self._index

    def __len__(self) -> int:
        return len(self.index())

    def __iter__(self) -> Iterator[SnapshotMeta]:
        return iter(self.index().values())

    def has(self, sha256: str) -> bool:
        """True iff the body exists on disk (the index alone is not enough)."""
        return self.text_path(sha256).exists()

    def find(
        self,
        *,
        oldid: Optional[int] = None,
        url: Optional[str] = None,
        doi: Optional[str] = None,
        title: Optional[str] = None,
        lang: Optional[str] = None,
    ) -> Optional[SnapshotMeta]:
        """First index entry matching every given key (``oldid`` also matches ``lang``)."""
        for m in self.index().values():
            if oldid is not None and m.oldid != oldid:
                continue
            if lang is not None and m.lang != lang:
                continue
            if url is not None and url not in (m.url, m.resolved_url):
                continue
            if doi is not None and m.doi != doi:
                continue
            if title is not None and title not in (m.title, m.resolved_title):
                continue
            return m
        return None

    # -- write ------------------------------------------------------------ #
    def put(self, text: str, meta: dict[str, Any] | SnapshotMeta) -> SnapshotMeta:
        """Write body + sidecar, append to the index. Idempotent per sha256.

        ``meta`` may omit ``sha256`` and ``text_length``; both are derived.
        Re-putting an existing sha256 leaves the body alone and refreshes the
        sidecar (a later ``retrieved`` date is still a fact about the fetch).
        """
        sha = sha256_text(text)
        if isinstance(meta, SnapshotMeta):
            d = meta.to_dict()
        else:
            d = dict(meta)
        d["sha256"] = sha
        d["text_length"] = len(text)
        record = SnapshotMeta.from_dict(d)

        self.root.mkdir(parents=True, exist_ok=True)
        if not self.text_path(sha).exists():
            self.text_path(sha).write_text(text, encoding="utf-8")
        self.meta_path(sha).write_text(
            json.dumps(record.to_dict(), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        idx = self.index()
        if sha not in idx:
            with self.index_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record.to_dict(), ensure_ascii=False, sort_keys=True) + "\n")
        idx[sha] = record
        return record

    # -- read ------------------------------------------------------------- #
    def get_text(self, sha256: str) -> str:
        return self.text_path(sha256).read_text(encoding="utf-8")

    def get_meta(self, sha256: str) -> SnapshotMeta:
        m = self.index().get(sha256)
        if m is not None:
            return m
        return SnapshotMeta.from_dict(json.loads(self.meta_path(sha256).read_text(encoding="utf-8")))

    # -- maintenance ------------------------------------------------------ #
    def rebuild_index(self) -> int:
        """Rewrite ``index.jsonl`` from the sidecars on disk. Returns the count."""
        records = []
        for p in sorted(self.root.glob("*.json")):
            if p.name == INDEX_NAME:
                continue
            records.append(SnapshotMeta.from_dict(json.loads(p.read_text(encoding="utf-8"))))
        self.root.mkdir(parents=True, exist_ok=True)
        with self.index_path.open("w", encoding="utf-8") as fh:
            for r in records:
                fh.write(json.dumps(r.to_dict(), ensure_ascii=False, sort_keys=True) + "\n")
        self._index = {r.sha256: r for r in records}
        return len(records)

    def verify_integrity(self) -> list[str]:
        """Return the sha256s whose body does not hash to its own name."""
        bad = []
        for sha in self.index():
            p = self.text_path(sha)
            if p.exists() and sha256_text(p.read_text(encoding="utf-8")) != sha:
                bad.append(sha)
        return bad

    def total_bytes(self, bodies: bool = True, sidecars: bool = True) -> int:
        total = 0
        for sha in self.index():
            if bodies and self.text_path(sha).exists():
                total += self.text_path(sha).stat().st_size
            if sidecars and self.meta_path(sha).exists():
                total += self.meta_path(sha).stat().st_size
        if self.index_path.exists():
            total += self.index_path.stat().st_size
        return total
