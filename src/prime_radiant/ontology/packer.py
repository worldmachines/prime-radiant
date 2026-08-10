"""Context packer — bound paths in, a budgeted :class:`ContextBundle` out.

Plan §16.2.3: *budget-aware assembly: from bound paths, pull card slices
(digest line + only the fields the path actually binds: the relevant snapshot
rows, the specific tension items, the coupling records), never whole cards;
hard token budget with per-section allocation; emits a provenance map (context
item → binding path) that flows into citations. This replaces naive
digest-stuffing for path-aware heads and is the concrete answer to Gemma's
context limit.*

:class:`PathContextAssembler` is the second implementation of
:class:`prime_radiant.trunk.context.ContextAssembler`, so::

    ask(question, head="query", context_assembler=PathContextAssembler("causal_chain"))

works with no change to ``ask``, to any head, or to the loop.

Why slices, not cards
---------------------

A Machine Card is thousands of characters; Gemma's window holds a few tens of
thousands. Packing whole cards for a five-hop path would spend the entire
budget on four cards' worth of prose, most of it irrelevant to the path. So a
slice is: **the digest line, plus the specific facts this path bound** — the
coupling record that was traversed, the tension row that matched, the state
variable that was shared. Everything else about the card stays out. The model
can always pull the rest with ``fetch_card_payload``; the point of the packer
is to spend the window on what the ontology says matters.

Budget allocation
-----------------

``run_context`` is reserved first (it is small and always required — the
reference year and corpus stamp). The remainder is split by
:data:`DEFAULT_ALLOCATION`:

===============  =====  =================================================
section          share  what it holds
===============  =====  =================================================
``paths``        20%    the walked chains, most-relevant first
``ledger``       25%    prime-mover / brief rows the paths anchor on
``cards``        55%    the card slices
===============  =====  =================================================

Sections are filled in that order and each **may borrow the unspent remainder
of the ones before it**, so a thin ledger hands its slack to the card slices
rather than wasting it. Items are whole-or-omitted — a slice is never cut in
half — and every omission is counted in ``bundle.stats``. A final guard
enforces the hard cap regardless.

Provenance
----------

Every context item is its own :class:`ContextSection`, so the bundle's
``provenance`` map has **one entry per item** rather than one per category.
Each source string names the binding path that produced the item, e.g.::

    ontology:causal_chain@v1|path=3|binding=downstream_machine|
        chain=prime_mover→mover_machine→downstream_machine

which is what §17.1's level-1 disclosure ("the path the system took") renders.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

from ..trunk import config as trunk_config
from ..trunk import digest as digest_mod
from ..trunk.context import ContextBundle, ContextSection
from ..trunk.hindcast import HindcastPolicy, HindcastRedactor
from .grammars import Grammar, Hop, get_grammar
from .walker import BoundPath, BoundValue, WalkResult, walk

#: Default hard character budget for the whole bundle. Deliberately below the
#: digest assembler's 60k: the point of a path is to need less.
DEFAULT_CHAR_BUDGET = 24_000

#: Fractions of the post-``run_context`` budget. See the module docstring.
DEFAULT_ALLOCATION: dict[str, float] = {
    "paths": 0.20,
    "ledger": 0.25,
    "cards": 0.55,
}

#: Order sections are filled in — earlier sections hand their slack onward.
_FILL_ORDER: tuple[str, ...] = ("paths", "ledger", "cards")

#: Characters of the card's one-line function kept in a slice header.
_SLICE_FUNCTION_CHARS = 220

#: Most bound facts rendered per card slice.
_MAX_FACTS_PER_CARD = 8

#: Most path chains rendered in the ``paths`` section.
_MAX_RENDERED_PATHS = 12

#: Characters :meth:`ContextBundle.render` inserts between two sections. Every
#: item is charged for it, so a section rendered to exactly its allowance must
#: reserve it too — otherwise it overflows by two characters and is dropped.
_SECTION_SEPARATOR = 2


@dataclass
class _Item:
    """One candidate context item, before budgeting."""

    name: str
    content: str
    source: str
    category: str

    @property
    def size(self) -> int:
        return len(self.content)


class PathContextAssembler:
    """Walk a grammar, pack the bound paths, hand the trunk a bundle.

    Parameters
    ----------
    grammar:
        A :class:`~prime_radiant.ontology.grammars.Grammar` or a registered
        grammar id.
    char_budget:
        Hard cap on the assembled bundle. Never exceeded.
    max_paths:
        Cap on paths walked (default: the grammar's own ``max_paths``).
    allocation:
        Override :data:`DEFAULT_ALLOCATION`. Keys are normalised to sum to 1.
    fallback_to_digest:
        When the walk yields nothing (a missing ledger, an unembedded corpus, a
        grammar that binds no path in this corpus), fall back to the standard
        corpus index so the head still has *something* to reason from. The
        fallback is recorded in ``stats`` and in the sidecar — a path-conditioned
        answer must never silently become an unconditioned one.
    """

    def __init__(
        self,
        grammar: Grammar | str,
        *,
        char_budget: int = DEFAULT_CHAR_BUDGET,
        max_paths: int | None = None,
        allocation: Mapping[str, float] | None = None,
        fallback_to_digest: bool = True,
    ) -> None:
        self.grammar = get_grammar(grammar) if isinstance(grammar, str) else grammar
        self.char_budget = int(char_budget)
        self.max_paths = max_paths
        self.allocation = _normalise_allocation(allocation or DEFAULT_ALLOCATION)
        self.fallback_to_digest = fallback_to_digest

    @property
    def name(self) -> str:
        """Assembler name recorded on the ``HeadResult`` (plan §16.2.4)."""
        return f"path:{self.grammar.id}"

    # -- ContextAssembler ---------------------------------------------------- #

    def assemble(
        self,
        question: str,
        head: Any,
        db: Any,
        **kwargs: Any,
    ) -> ContextBundle:
        root = Path(kwargs.get("root") or trunk_config.project_root())
        result = walk(self.grammar, db, max_paths=self.max_paths)
        policy = kwargs.get("hindcast")
        hindcast_report: dict[str, Any] | None = None
        if isinstance(policy, HindcastPolicy):
            result, hindcast_report = _filter_walk(result, db, policy)
        cards = _card_index(db, result)
        manifest_hash = _corpus_manifest_hash(db, root)

        run_context = ContextSection(
            name="run_context",
            content=_run_context(
                grammar=self.grammar,
                result=result,
                ref_year=kwargs.get("ref_year", 2026),
                pivot_year=kwargs.get("pivot_year"),
                register=kwargs.get("register"),
                hearer=kwargs.get("hearer"),
                manifest_hash=manifest_hash,
            ),
            source="trunk.api",
        )

        remaining = max(self.char_budget - run_context.char_count, 0)
        # The path narrative is the one item that must never be dropped whole —
        # it is what makes the rest of the bundle interpretable. So it is
        # rendered to fit its allowance (fewer chains) rather than omitted.
        items = _build_items(
            self.grammar,
            result,
            cards,
            paths_allowance=max(
                int(remaining * self.allocation.get("paths", 0.0)) - _SECTION_SEPARATOR,
                0,
            ),
        )
        kept, omitted = _apply_budget(
            items, budget=remaining, allocation=self.allocation
        )
        sections = [run_context, *(_to_section(i) for i in kept)]

        stats: dict[str, Any] = {
            "grammar": self.grammar.key,
            "char_budget": self.char_budget,
            "paths_bound": result.stats.get("paths_bound", 0),
            "paths_returned": len(result.paths),
            "items_kept": len(kept),
            "items_omitted": len(omitted),
            "omitted_by_category": _count_by_category(omitted),
            "degraded": result.degraded,
            "allocation": dict(self.allocation),
        }

        fell_back = False
        if not result.paths and self.fallback_to_digest:
            used = sum(s.char_count + 2 for s in sections)
            fallback = _digest_fallback(db, root, self.char_budget - used, policy)
            if fallback is not None:
                sections.append(fallback)
                fell_back = True
        stats["fell_back_to_digest"] = fell_back

        sidecar: dict[str, Any] = {
            "ontological_path": _sidecar(self.grammar, result, fell_back),
            "material_index": {"cards": {k: "" for k in cards}},
        }
        if hindcast_report is not None:
            stats["hindcast_pivot_year"] = hindcast_report.get("pivot_year")
            sidecar["hindcast"] = hindcast_report

        bundle = ContextBundle(
            sections=tuple(sections),
            corpus_manifest_hash=manifest_hash,
            stats=stats,
            sidecar=sidecar,
        )
        return _enforce_hard_cap(bundle, self.char_budget)


# --------------------------------------------------------------------------- #
# Item construction                                                            #
# --------------------------------------------------------------------------- #


def _build_items(
    grammar: Grammar,
    result: WalkResult,
    cards: Mapping[str, Mapping[str, Any]],
    *,
    paths_allowance: int,
) -> list[_Item]:
    """Candidate items: the path chains, the ledger rows, the card slices."""
    items: list[_Item] = []

    if result.paths:
        items.append(
            _Item(
                name="ontological_path",
                content=_render_paths(grammar, result, allowance=paths_allowance),
                source=f"ontology:{grammar.key}:walk",
                category="paths",
            )
        )

    # Facts and ledger rows, collected in rank order so the first path that
    # touches a card owns its provenance string.
    facts: dict[str, list[str]] = {}
    provenance: dict[str, str] = {}
    ledger_rows: dict[str, tuple[str, str]] = {}  # id -> (rendered, provenance)

    for index, path in enumerate(result.paths):
        chain = "→".join(b.binding for b in path.bindings)
        for bound in path.bindings:
            hop = grammar.hop_by_binding(bound.binding)
            for card_id, text in _facts_for(grammar, hop, bound, path, cards):
                bucket = facts.setdefault(card_id, [])
                if text not in bucket:
                    bucket.append(text)
                provenance.setdefault(
                    card_id,
                    f"ontology:{grammar.key}|path={index}|binding={bound.binding}|chain={chain}",
                )
            if hop is not None and hop.table in ("prime_movers", "briefs") and bound.key:
                ledger_rows.setdefault(
                    bound.key,
                    (
                        _render_ledger_row(hop.table, bound),
                        f"ontology:{grammar.key}|path={index}|binding={bound.binding}"
                        f"|table={hop.table}|chain={chain}",
                    ),
                )
        # Cards bound by the path but carrying no fact still deserve a slice.
        for node_id in path.node_ids:
            if node_id in cards:
                facts.setdefault(node_id, [])
                provenance.setdefault(
                    node_id,
                    f"ontology:{grammar.key}|path={index}|chain={chain}",
                )

    for row_id, (rendered, source) in ledger_rows.items():
        items.append(
            _Item(name=f"ledger:{row_id}", content=rendered, source=source, category="ledger")
        )
    for card_id, card_facts in facts.items():
        card = cards.get(card_id)
        if card is None:
            continue
        items.append(
            _Item(
                name=f"card:{card_id}",
                content=_render_card_slice(card, card_facts),
                source=provenance.get(card_id, f"ontology:{grammar.key}"),
                category="cards",
            )
        )
    return items


def _facts_for(
    grammar: Grammar,
    hop: Hop | None,
    bound: BoundValue,
    path: BoundPath,
    cards: Mapping[str, Mapping[str, Any]],
) -> list[tuple[str, str]]:
    """``[(card_id, fact text), …]`` this binding contributes to card slices.

    Driven entirely by *hop kind* and the anchor's table — never by grammar id,
    so a new grammar built from the same hop kinds renders without edits here.
    """
    if hop is None:
        return []
    by_name = path.by_name
    out: list[tuple[str, str]] = []

    if hop.kind == "edge":
        anchor = by_name.get(str(hop.anchor))
        anchor_id = anchor.key if anchor else None
        edge = by_name.get(hop.binds_edge) if hop.binds_edge else None
        # Both endpoints get the record, each phrased toward the other. A
        # non-card far endpoint (an ``:era-*`` property node, a lineage node)
        # simply has no slice of its own, so only the anchor records it.
        for card_id, other in ((anchor_id, bound.key), (bound.key, anchor_id)):
            if card_id in cards:
                out.append((str(card_id), _render_edge(edge, bound, other)))

    elif hop.kind == "shared_target":
        left = by_name.get(str(hop.anchor))
        right = by_name.get(str(hop.anchor2))
        for owner, other in ((left, right), (right, left)):
            if owner and owner.key in cards:
                out.append(
                    (
                        str(owner.key),
                        f"shares {bound.key} with {other.key if other else '?'}",
                    )
                )

    elif hop.kind == "embed_neighbors":
        anchor = by_name.get(str(hop.anchor))
        distance = bound.get("distance")
        detail = f" (cosine distance {float(distance):.3f})" if distance is not None else ""
        if anchor and anchor.key in cards:
            out.append((str(anchor.key), f"embedding neighbour: {bound.key}{detail}"))
        if bound.key in cards and anchor:
            out.append((str(bound.key), f"embedding neighbour of {anchor.key}{detail}"))

    elif hop.kind == "expand_list":
        anchor = by_name.get(str(hop.anchor))
        anchor_hop = grammar.hop_by_binding(anchor.binding) if anchor else None
        if bound.key in cards and anchor is not None:
            if anchor_hop is not None and anchor_hop.table == "prime_movers":
                out.append((str(bound.key), _render_prime_mover_fact(anchor)))
            else:
                out.append((str(bound.key), f"named by {anchor.key}"))

    elif hop.table == "tensions":
        text = _render_tension(bound)
        for machine in bound.get("machines") or []:
            if str(machine) in cards:
                out.append((str(machine), text))

    elif bound.kind == "row" and hop.table == "snapshots":  # pragma: no cover
        out.append((str(bound.get("card_id")), _render_snapshot(bound)))

    return out


# --------------------------------------------------------------------------- #
# Rendering                                                                    #
# --------------------------------------------------------------------------- #


def _render_paths(grammar: Grammar, result: WalkResult, *, allowance: int) -> str:
    """The walked chains, rendered to fit ``allowance``.

    This section is never dropped whole — without it the card slices below
    have no stated reason for being in the window — so it degrades in three
    stages instead: the prose header (description + ranking rule) is dropped
    first, then chains are added highest-rank-first only while they fit, and
    the whole thing is hard-truncated as a last resort.
    """
    essential = [
        f"ONTOLOGICAL PATH — {grammar.key}",
        f"{len(result.paths)} bound path(s); the context below is exactly what "
        "these paths touch, not the whole corpus:",
    ]
    prose = [_wrap(grammar.description), f"Ranking: {grammar.ranking_note}", ""]
    notes = [f"  note: {note}" for note in result.notes]

    head = essential
    if len(("\n".join(essential + prose))) + 160 <= allowance:
        head = [essential[0], *prose, essential[1]]
    used = len("\n".join(head))

    # Reserve room for the "N further paths" line up front, so a single long
    # chain cannot crowd out the fact that the view is partial.
    hidden_line = lambda n: f"  … {n} further bound path(s) not shown"  # noqa: E731
    reserved = len(hidden_line(len(result.paths))) + 1

    chains: list[str] = []
    for index, path in enumerate(result.paths[:_MAX_RENDERED_PATHS]):
        line = f"  {index}. {path.chain()}"
        room = allowance - used - reserved - 1
        if len(line) > room:
            # One chain can be longer than the entire allowance. Elide that
            # first chain rather than let it truncate the section out from
            # under the "N further paths" line.
            if chains or room < 24:
                break
            line = line[: room - 1] + "…"
        chains.append(line)
        used += len(line) + 1

    hidden = len(result.paths) - len(chains)
    tail: list[str] = []
    if hidden > 0:
        tail.append(hidden_line(hidden))
    for note in notes:
        if used + len(note) + 1 > allowance:
            break
        tail.append(note)
        used += len(note) + 1
    return "\n".join(head + chains + tail)[:allowance]


def _render_card_slice(card: Mapping[str, Any], facts: Sequence[str]) -> str:
    """Digest line + only the facts the path bound. Never the whole card."""
    digest = digest_mod.card_digest(card, max_function_chars=_SLICE_FUNCTION_CHARS)
    if digest is None:
        return f"{card.get('id')}"
    era = "/".join(p for p in (digest.era, digest.phase) if p) or "?"
    header = f"{digest.id} | {era} | {digest.window}"
    if digest.currency_index is not None:
        header += f" | currency {digest.currency_index:.2f}"
    if digest.name and digest.name != digest.id:
        header += f" | {digest.name}"
    lines = [header]
    if digest.function:
        lines.append(f"  function: {digest.function}")
    for fact in facts[:_MAX_FACTS_PER_CARD]:
        lines.append(f"  - {fact}")
    if len(facts) > _MAX_FACTS_PER_CARD:
        lines.append(f"  - … {len(facts) - _MAX_FACTS_PER_CARD} further bound facts")
    return "\n".join(lines)


def _render_edge(edge: BoundValue | None, node: BoundValue, other: Any = None) -> str:
    """One coupling / succession / property record, as the path traversed it."""
    target = other if other is not None else node.key
    if edge is None:
        return f"{node.get('predicate') or 'linked'} → {target}"
    parts = [f"{edge.get('predicate')} → {target}"]
    if edge.get("kind"):
        parts.append(f"kind={edge.get('kind')}")
    weight = edge.get("weight")
    if weight is not None:
        parts.append(f"strength={float(weight):.2f}")
    t_from, t_to = edge.get("t_from"), edge.get("t_to")
    if t_from is not None or t_to is not None:
        parts.append(f"window={t_from if t_from is not None else '?'}–{t_to or 'present'}")
    attrs = edge.get("attrs")
    if isinstance(attrs, dict):
        for key in ("causal_kind", "path_type", "observable_signal", "succession_type"):
            if attrs.get(key):
                parts.append(f"{key}={attrs[key]}")
    return " | ".join(parts)


def _render_tension(bound: BoundValue) -> str:
    phase = bound.get("phase") or "phase?"
    kind = bound.get("kind") or "tension"
    text = f"tension [{phase}] {kind}: {_wrap(bound.get('claim') or '', 300)}"
    signal = bound.get("rupture_signal")
    if signal:
        text += f" — rupture signal: {_wrap(signal, 220)}"
    return text


def _render_prime_mover_fact(bound: BoundValue) -> str:
    integrable = bound.get("integrable")
    parts = [
        f"prime mover {bound.get('var')} compounds here",
        f"trajectory={bound.get('trajectory_class')}",
        f"integrable={'yes' if integrable else 'no'}",
    ]
    doubling = bound.get("doubling_estimate")
    if doubling is not None:
        parts.append(f"doubling≈{float(doubling):.1f}y")
    return " | ".join(parts)


def _render_ledger_row(table: str | None, bound: BoundValue) -> str:
    if table == "prime_movers":
        lines = [
            f"PRIME MOVER {bound.key}",
            f"  variable: {bound.get('var')}",
            f"  trajectory: {bound.get('trajectory_class')} | "
            f"integrable: {'yes' if bound.get('integrable') else 'no'} | "
            f"confidence: {bound.get('confidence')}",
        ]
        machines = bound.get("machine_ids") or []
        if machines:
            lines.append(f"  machines: {', '.join(str(m) for m in machines[:8])}")
        return "\n".join(lines)
    if table == "briefs":
        return "\n".join(
            [
                f"BRIEF {bound.key}",
                f"  question: {_wrap(bound.get('question') or '', 400)}",
                f"  era/phase: {bound.get('era_phase')} | "
                f"armed fraction: {bound.get('armed_fraction')}",
            ]
        )
    return f"{table} {bound.key}"


def _render_snapshot(bound: BoundValue) -> str:  # pragma: no cover
    return (
        f"snapshot {bound.key} | {bound.get('era')}/{bound.get('phase')} "
        f"{bound.get('year_from')}–{bound.get('year_to')} | state={bound.get('state')}"
    )


def _run_context(
    *,
    grammar: Grammar,
    result: WalkResult,
    ref_year: int,
    pivot_year: int | None,
    register: str | None,
    hearer: str | None,
    manifest_hash: str | None,
) -> str:
    lines = [
        "RUN CONTEXT",
        f'- reference year ("now"): {ref_year}',
        f"- context assembled by ontological path: {grammar.key}",
        f"- bound paths: {len(result.paths)}",
    ]
    if manifest_hash:
        lines.append(f"- corpus manifest: sha256:{manifest_hash[:16]}…")
    if result.degraded:
        lines.append("- NOTE: this grammar could not run here; see the notes below.")
    if pivot_year is not None:
        lines.append(
            f"- pivot year: {pivot_year} — reason from the corpus as it stood at "
            f"{pivot_year}; treat later cards as not yet known."
        )
    if register:
        lines.append(f"- register: {register}")
    if hearer:
        lines.append(f"- hearer: {hearer}")
    return "\n".join(lines)


def _wrap(text: str, limit: int = 400) -> str:
    collapsed = " ".join(str(text or "").split())
    return collapsed if len(collapsed) <= limit else collapsed[: limit - 1] + "…"


# --------------------------------------------------------------------------- #
# Budgeting                                                                    #
# --------------------------------------------------------------------------- #


def _normalise_allocation(allocation: Mapping[str, float]) -> dict[str, float]:
    total = sum(max(float(v), 0.0) for v in allocation.values()) or 1.0
    return {k: max(float(v), 0.0) / total for k, v in allocation.items()}


def _apply_budget(
    items: Sequence[_Item],
    *,
    budget: int,
    allocation: Mapping[str, float],
) -> tuple[list[_Item], list[_Item]]:
    """Keep whole items within the per-category allowance; return (kept, omitted).

    Categories are filled in :data:`_FILL_ORDER`; each inherits whatever the
    previous ones did not spend, so a thin ledger funds more card slices.
    """
    kept: list[_Item] = []
    omitted: list[_Item] = []
    by_category: dict[str, list[_Item]] = {}
    for item in items:
        by_category.setdefault(item.category, []).append(item)

    carry = 0
    spent_total = 0
    for category in _FILL_ORDER:
        allowance = int(budget * allocation.get(category, 0.0)) + carry
        spent = 0
        for item in by_category.get(category, []):
            cost = item.size + _SECTION_SEPARATOR
            if spent + cost <= allowance and spent_total + cost <= budget:
                kept.append(item)
                spent += cost
                spent_total += cost
            else:
                omitted.append(item)
        carry = allowance - spent

    for category, group in by_category.items():
        if category not in _FILL_ORDER:
            omitted.extend(group)
    return kept, omitted


def _enforce_hard_cap(bundle: ContextBundle, budget: int) -> ContextBundle:
    """Last line of defence: drop trailing sections until inside the budget.

    ``_apply_budget`` already fits everything; this guarantees the invariant
    holds even for a pathological ``run_context`` or a future section that
    bypasses the allowance, so callers can rely on ``char_count <= budget``.
    """
    if bundle.char_count <= budget:
        return bundle
    sections = list(bundle.sections)
    # Never pop below one section: at a pathological budget the run context is
    # truncated rather than the bundle going empty, so the model always learns
    # the reference year and which grammar produced its window.
    while len(sections) > 1 and _rendered_size(sections) > budget:
        sections.pop()
    if sections and sections[0].char_count > budget:
        first = sections[0]
        sections = [
            ContextSection(
                name=first.name, content=first.content[:budget], source=first.source
            )
        ]
    return ContextBundle(
        sections=tuple(sections),
        corpus_manifest_hash=bundle.corpus_manifest_hash,
        stats={**bundle.stats, "hard_cap_trimmed": True},
        sidecar=bundle.sidecar,
    )


def _rendered_size(sections: Sequence[ContextSection]) -> int:
    return sum(s.char_count for s in sections)


def _count_by_category(items: Sequence[_Item]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for item in items:
        counts[item.category] = counts.get(item.category, 0) + 1
    return counts


def _to_section(item: _Item) -> ContextSection:
    return ContextSection(name=item.name, content=item.content, source=item.source)


# --------------------------------------------------------------------------- #
# Sidecar + corpus helpers                                                     #
# --------------------------------------------------------------------------- #


def _sidecar(grammar: Grammar, result: WalkResult, fell_back: bool) -> dict[str, Any]:
    """The ``ontological_path`` sidecar entry (plan §16.2.4).

    ``grammar`` + ``bound_nodes`` are the contract; the rest is what §17.1's
    level-1 disclosure needs to render the path without re-running the walk.
    """
    return {
        "grammar": grammar.key,
        "grammar_id": grammar.id,
        "grammar_version": grammar.version,
        "bound_nodes": list(result.bound_nodes),
        "path_count": len(result.paths),
        "chains": [p.chain() for p in result.paths[:_MAX_RENDERED_PATHS]],
        "paths": [p.as_dict() for p in result.paths[:_MAX_RENDERED_PATHS]],
        "ranking_note": grammar.ranking_note,
        "degraded": result.degraded,
        "fell_back_to_digest": fell_back,
        "notes": list(result.notes),
    }


def _card_index(db: Any, result: WalkResult) -> dict[str, Mapping[str, Any]]:
    """The ``cards`` rows for every node the walk bound (embeddings excluded)."""
    wanted = [n for n in result.bound_nodes if n.startswith(("machine:", "place:", "path:"))]
    if not wanted:
        return {}
    from .walker import CARD_PROJECTION, _decode

    placeholders = ", ".join("?" for _ in wanted)
    try:
        rows = db.execute(
            f"SELECT {', '.join(CARD_PROJECTION)} FROM cards "
            f"WHERE id IN ({placeholders}) ORDER BY id",
            wanted,
        ).fetchall()
    except Exception:  # noqa: BLE001 — a thin DB just means no slices
        return {}
    return {
        str(row[0]): _decode(dict(zip(CARD_PROJECTION, row)), "cards") for row in rows
    }


def _corpus_manifest_hash(db: Any, root: Path) -> str | None:
    """Invariant 3's corpus stamp: the digest artifact's, or one computed now."""
    try:
        _, jsonl_path = trunk_config.digest_paths(root)
        if jsonl_path.is_file():
            manifest_hash, digests = digest_mod.load_jsonl(
                jsonl_path.read_text(encoding="utf-8")
            )
            if digests:
                return manifest_hash
    except Exception:  # noqa: BLE001 — fall through to computing it
        pass
    try:
        rows = db.execute(
            "SELECT id, name, description, parent_machine, phase_in_parent, "
            "t_active_start, t_active_end, currency_index, payload "
            "FROM cards ORDER BY id"
        ).fetchall()
    except Exception:  # noqa: BLE001
        return None
    columns = (
        "id",
        "name",
        "description",
        "parent_machine",
        "phase_in_parent",
        "t_active_start",
        "t_active_end",
        "currency_index",
        "payload",
    )
    digests = digest_mod.build_corpus_digest(dict(zip(columns, r)) for r in rows)
    return digest_mod.corpus_manifest_hash(digests) if digests else None


_FALLBACK_PREFIX = (
    "NOTE: the ontological path bound no context for this corpus, so the "
    "flat corpus index follows as a fallback.\n\n"
)


def _filter_walk(
    result: WalkResult, db: Any, policy: HindcastPolicy
) -> tuple[WalkResult, dict[str, Any]]:
    """Drop bound paths that touch a card the pivot year could not see.

    A path is whole-or-nothing: a chain with one hop removed is not a shorter
    chain, it is a different (and false) claim about how the corpus connects.
    So the unit of filtering is the path.

    Scope note (see :mod:`prime_radiant.trunk.hindcast`): this filters the
    *walk*, which removes post-pivot card slices and post-pivot chains. It does
    not re-rank — the walk's ordering was computed over the whole corpus, so a
    hindcast path bundle is a pivot-visible subset of a present-day ranking,
    not the ranking a pivot-year walker would have produced.
    """
    gate = HindcastRedactor(db, policy)
    kept = tuple(
        path
        for path in result.paths
        if all(gate.card_visible(node_id) for node_id in path.node_ids)
    )
    dropped = len(result.paths) - len(kept)
    notes = result.notes
    if dropped:
        notes = notes + (
            f"hindcast({policy.pivot_year}): {dropped} of {len(result.paths)} "
            "bound paths withheld — they touch cards that had not begun by the "
            "pivot year",
        )
    report = {
        "pivot_year": policy.pivot_year,
        "paths_before": len(result.paths),
        "paths_visible": len(kept),
        "paths_dropped": dropped,
        "dropped_sample": sorted(gate.notes.dropped_ids)[:20],
        "scope": "paths and card slices; the walk's ranking is not re-derived",
    }
    return dataclasses.replace(result, paths=kept, notes=notes), report


def _digest_fallback(
    db: Any, root: Path, budget: int, policy: HindcastPolicy | None = None
) -> ContextSection | None:
    """Standard corpus index, used only when the walk bound nothing.

    ``render_context_index`` treats its ``max_chars`` as a target for the card
    lines and overshoots it by its header, so the result is hard-truncated to
    what is actually left — the packer's budget is a cap, not a target.

    ``policy`` travels through so a hindcast that falls back to the digest
    falls back to the *filtered* digest: the fallback must not be the leak.
    """
    inner = budget - len(_FALLBACK_PREFIX)
    if inner <= 0:
        return None
    from ..trunk.context import DigestContextAssembler

    try:
        bundle = DigestContextAssembler(char_budget=inner).assemble(
            "", None, db, root=root, hindcast=policy
        )
    except Exception:  # noqa: BLE001 — no corpus index available; go without
        return None
    index = next((s for s in bundle.sections if s.name == "corpus_index"), None)
    if index is None or not index.content:
        return None
    return ContextSection(
        name="corpus_index_fallback",
        content=(_FALLBACK_PREFIX + index.content)[:budget],
        source=f"fallback:{index.source}",
    )


__all__ = [
    "DEFAULT_ALLOCATION",
    "DEFAULT_CHAR_BUDGET",
    "PathContextAssembler",
]
