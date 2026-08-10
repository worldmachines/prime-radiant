"""``sidecar.atlas_view`` — the link that shows how an answer was arrived at.

Plan §18.2:

    Every prophecy sidecar and every WS3 sealed entry gains an ``atlas_view``
    field: the link that shows **how the prophecy was arrived at**, rendered as
    a highlighted constellation at the relevant year. §17 level-1 disclosure
    gains an "open in Atlas" affordance pointing at the same URL. (The §16
    ``bound_nodes`` are exactly the payload.)

Clarified in §18.1 for the inquiry surface: *inquiry outputs are themselves a
kind of prophecy: every inquiry answer links back to an ``atlas_view`` showing
its bound nodes.* So this is built for **every** head, not just prophecy.

The Atlas's URL contract (``site/atlas/app.js``) is four query params:

``y``
    scrub year.
``sel``
    the selected card id.
``grammar`` + ``nodes``
    the highlighted constellation — an ontological-path grammar id plus the
    bound node ids in traversal order. The Atlas only forms a constellation
    when **both** are present, so this module never emits one without the
    other.

This is a pure function over the sidecar and the result's cited ids: no DB, no
network, no clock. The Atlas view is a *rendering of the existing record*
(§18.1), which is exactly why it can be reconstructed from a stored HeadResult
long after the run.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence
from urllib.parse import urlencode

#: Site-root-relative path of the Atlas page.
ATLAS_PATH = "/atlas/"

#: Cap on ids in the ``nodes`` param — a constellation is a highlighted path,
#: not the whole corpus, and browsers have URL length limits.
MAX_NODES = 40

#: Only node-shaped ids belong in ``nodes``/``sel``; edge ids name couplings,
#: which the Atlas highlights via their endpoints, not directly.
_NODE_PREFIXES = ("machine:", "place:", "path:", "instance:", "snapshot:")


def _node_ids(values: Sequence[Any] | None) -> list[str]:
    """Node-shaped ids from ``values``, deduped, order preserved."""
    seen: dict[str, None] = {}
    for value in values or ():
        if isinstance(value, str) and value.startswith(_NODE_PREFIXES):
            seen.setdefault(value, None)
    return list(seen)


def build_atlas_view(
    *,
    sidecar: Mapping[str, Any] | None = None,
    cited_card_ids: Sequence[str] | None = None,
    pivot_year: int | None = None,
    ref_year: int | None = None,
    atlas_path: str = ATLAS_PATH,
) -> str:
    """The Atlas deep link for one head result (plan §18.2).

    Rules, in the order they resolve:

    * **year** — ``pivot_year`` when the run had one (the year the output is
      *about*), else ``ref_year`` (the corpus's "now"). Always emitted; a view
      with no year is not a view of anything.
    * **nodes** — ``sidecar["ontological_path"]["bound_nodes"]`` when WS7's
      packer bound a path, else the run's ``cited_card_ids``. The §16 bound
      nodes are the better payload because they are the path the reasoning
      *walked*; citations are only where it stopped.
    * **grammar** — ``sidecar["ontological_path"]["grammar"]``, emitted only
      when ``nodes`` are the grammar's own bound nodes. The Atlas renders it as
      *"view arrived via <grammar>"*; putting that banner over a citation list
      the grammar did not produce would be a false claim about provenance, so a
      grammar that bound nothing is dropped rather than borrowed.
    * **sel** — the first cited id, falling back to the first bound node. What
      the reader should be looking at when the map opens.

    Ids that are not node-shaped (coupling/cross-era edge ids) are dropped from
    ``nodes`` and ``sel``.
    """
    sidecar = sidecar or {}
    year = pivot_year if pivot_year is not None else ref_year

    path = sidecar.get("ontological_path")
    grammar: str | None = None
    bound: list[str] = []
    if isinstance(path, Mapping):
        candidate = path.get("grammar")
        grammar = candidate if isinstance(candidate, str) and candidate else None
        bound = _node_ids(path.get("bound_nodes"))

    cited = _node_ids(cited_card_ids)
    from_path = bool(bound)
    nodes = (bound or cited)[:MAX_NODES]
    sel = (cited or bound or [None])[0]

    params: list[tuple[str, str]] = []
    if year is not None:
        params.append(("y", str(int(year))))
    if grammar and from_path and nodes:
        params.append(("grammar", grammar))
    if nodes:
        params.append(("nodes", ",".join(nodes)))
    if sel:
        params.append(("sel", sel))

    query = urlencode(params, safe=":,")
    return f"{atlas_path}?{query}" if query else atlas_path


__all__ = ["ATLAS_PATH", "MAX_NODES", "build_atlas_view"]
