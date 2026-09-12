"""Source pinning and snapshotting (WS-P1, ``docs/PLAN_PROVENANCE_AND_GRAPH.md`` §3).

The rule this package implements: **fetch once at authoring time, verify offline
forever after.** A citation carries a resolvable identity (``url`` / ``oldid`` /
``doi``) and the sha256 of a local plain-text snapshot; ``verify_span`` then checks
a ``quoted_span`` against that snapshot with a plain ``str.find`` and no network.

Modules
-------
``text``       HTML and PDF → plain text, whitespace normalisation, content hashing.
``store``      The content-addressed snapshot store under
               ``data/02_intermediate/source_snapshots/`` plus its ``index.jsonl``.
``fetch``      Rate-limited, retrying fetchers: MediaWiki API (pin by ``oldid``),
               generic URL, DOI — with PDF extraction and a Wayback fallback for
               hosts that block us. The only module that touches the network.
``verify``     ``verify_span`` — the offline check WS-N calls.
``citations``  Citation → (what to fetch) resolution, and ``snapshot_citation``.
``yaml_edit``  Targeted, style-preserving insertion of provenance keys into a
               card's citation mappings (the backfill's write path).

``docs/PROVENANCE.md`` is the user-facing description.
"""

from prime_radiant.provenance.store import SnapshotMeta, SnapshotStore
from prime_radiant.provenance.text import html_to_text, normalize_ws, pdf_to_text, sha256_text
from prime_radiant.provenance.verify import find_span, verify_span

__all__ = [
    "SnapshotStore",
    "SnapshotMeta",
    "html_to_text",
    "pdf_to_text",
    "normalize_ws",
    "sha256_text",
    "find_span",
    "verify_span",
]
