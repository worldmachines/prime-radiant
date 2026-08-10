"""The context-assembly seam — what enters the model's window, and from where.

Plan §16: the step that decides *what the model gets to see* sits behind its
own protocol, separate from the reasoning seam. Today there is exactly one
implementation, :class:`DigestContextAssembler`, which puts the run context
plus the budgeted corpus index (see :mod:`prime_radiant.trunk.digest`) into
the system prompt.

The seam exists because WS7 ("ontological paths") will add a neurosymbolic
packer that walks typed KG paths and packs card *slices* under a token
budget — Gemma's window is small and cards are long, so the ontology, not a
flat index, will choose what enters it. That packer implements
:class:`ContextAssembler` and is passed to
:func:`prime_radiant.trunk.api.ask`; no head or loop code changes.

A bundle is a list of named sections plus a **provenance map** (section name →
where its content came from). Provenance travels into the trace, so any answer
can be traced back not just to the cards it cited but to the context it was
shown.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol, Sequence, runtime_checkable

from . import config as trunk_config
from . import digest as digest_mod
from .heads import HeadSpec
from .hindcast import HindcastPolicy, filter_digests, render_notice

#: Cap on the ``material_index`` an assembler contributes to the sidecar. It is
#: the record of *what the model was shown* (plan §17.2) and the vocabulary a
#: head's symbolic verification may vouch a claim against, so it is bounded
#: rather than unbounded: a sidecar is a receipt, not a second copy of the KG.
MAX_MATERIAL_CARDS = 400


@dataclass(frozen=True)
class ContextSection:
    """One labelled block of context, with the source that produced it."""

    name: str
    content: str
    #: Where this block came from, e.g. ``digest:artifact:corpus_digest.jsonl``.
    source: str

    @property
    def char_count(self) -> int:
        return len(self.content)


@dataclass(frozen=True)
class ContextBundle:
    """Everything the assembler decided the model should see."""

    sections: tuple[ContextSection, ...] = ()
    #: Corpus version stamp of the material in this bundle (invariant 3).
    corpus_manifest_hash: str | None = None
    #: Assembler-specific counters (card counts, budgets, omissions).
    stats: dict[str, Any] = field(default_factory=dict)
    #: Structured provenance the assembler contributes to the head's sidecar.
    #: Merged into ``HeadResult.sidecar`` by :func:`prime_radiant.trunk.api.ask`
    #: before head-level keys are set, so a head parameter always wins. WS7's
    #: path packer puts ``ontological_path`` here (plan §16.2.4) — that is how
    #: an answer records *which ontology produced its worldview* without the
    #: loop or any head knowing that ontological paths exist.
    sidecar: dict[str, Any] = field(default_factory=dict)

    @property
    def provenance(self) -> dict[str, str]:
        """``{section name: source}`` — one entry per section."""
        return {section.name: section.source for section in self.sections}

    @property
    def char_count(self) -> int:
        return sum(section.char_count for section in self.sections)

    def render(self) -> str:
        """The bundle as one block of prompt text."""
        return "\n\n".join(s.content for s in self.sections if s.content)


@runtime_checkable
class ContextAssembler(Protocol):
    """Decides what context a head sees for a given question.

    Implementations must be deterministic for a fixed DB state — the trunk's
    first invariant covers context assembly as much as it covers the tools.
    """

    name: str

    def assemble(
        self,
        question: str,
        head: HeadSpec,
        db: Any,
        **kwargs: Any,
    ) -> ContextBundle:
        """Build the context bundle for ``question`` under ``head``.

        ``db`` is a live DuckDB connection to the corpus. Keyword arguments
        carry run parameters (``ref_year``, ``pivot_year``, ``register``,
        ``hearer``, ``root``); implementations should ignore what they don't
        use.
        """
        ...


class DigestContextAssembler:
    """Default assembler: run context + the budgeted corpus digest index.

    Prefers the ``corpus_digest.jsonl`` artifact written by the embeddings
    pipeline; falls back to building digests straight off the ``cards`` table
    so ``ask`` works on a freshly ingested corpus whose digest node hasn't run.

    **Hindcast filtering.** When ``ask`` passes a
    :class:`~prime_radiant.trunk.hindcast.HindcastPolicy` (a run with a pivot
    year under a head that declares hindcast semantics), the digest list is
    filtered to the cards visible at the pivot *before* it is rendered, and a
    notice above the index tells the model what it is looking at. This is the
    leak WS5 measured: without it a ``pivot_year=1963`` cell reads the
    subject's 2026 state off the index and trips the judge's PF1 hard fail.
    See :mod:`prime_radiant.trunk.hindcast` for why the filter lives inside the
    assembler rather than in a wrapper around it.
    """

    name = "digest"

    def __init__(self, char_budget: int = digest_mod.DEFAULT_CONTEXT_CHAR_BUDGET) -> None:
        self.char_budget = char_budget

    def assemble(
        self,
        question: str,
        head: HeadSpec,
        db: Any,
        **kwargs: Any,
    ) -> ContextBundle:
        root = Path(kwargs.get("root") or trunk_config.project_root())
        digests, manifest_hash, source = self._digests(db, root)

        policy = kwargs.get("hindcast")
        hindcast_report: dict[str, Any] | None = None
        if isinstance(policy, HindcastPolicy):
            digests, hindcast_report = filter_digests(digests, policy)
            source = f"{source}|hindcast:{policy.pivot_year}"

        run_context = _run_context_section(
            ref_year=kwargs.get("ref_year", 2026),
            pivot_year=kwargs.get("pivot_year"),
            register=kwargs.get("register"),
            hearer=kwargs.get("hearer"),
            manifest_hash=manifest_hash,
            card_count=len(digests),
            hindcast=policy if isinstance(policy, HindcastPolicy) else None,
        )
        index = digest_mod.render_context_index(digests, max_chars=self.char_budget)
        if hindcast_report is not None and isinstance(policy, HindcastPolicy):
            index = f"{render_notice(policy, hindcast_report)}\n\n{index}"

        sidecar: dict[str, Any] = {"material_index": _material_index(digests)}
        if hindcast_report is not None:
            sidecar["hindcast"] = hindcast_report

        return ContextBundle(
            sections=(
                ContextSection(name="run_context", content=run_context, source="trunk.api"),
                ContextSection(name="corpus_index", content=index, source=source),
            ),
            corpus_manifest_hash=manifest_hash,
            stats={
                "card_count": len(digests),
                "char_budget": self.char_budget,
                "index_chars": len(index),
                "hindcast_pivot_year": getattr(policy, "pivot_year", None),
            },
            sidecar=sidecar,
        )

    # -- internals ---------------------------------------------------------- #

    def _digests(
        self, db: Any, root: Path
    ) -> tuple[list[digest_mod.CardDigest], str | None, str]:
        _, jsonl_path = trunk_config.digest_paths(root)
        if jsonl_path.is_file():
            manifest_hash, digests = digest_mod.load_jsonl(
                jsonl_path.read_text(encoding="utf-8")
            )
            if digests:
                return digests, manifest_hash, f"digest:artifact:{jsonl_path.name}"

        rows = _card_rows(db)
        digests = digest_mod.build_corpus_digest(rows)
        manifest_hash = digest_mod.corpus_manifest_hash(digests) if digests else None
        return digests, manifest_hash, "digest:duckdb:cards"


def _card_rows(db: Any) -> list[dict[str, Any]]:
    """Minimal card projection for digest building (no embedding columns)."""
    from .api import TrunkError  # local import: api imports this module

    try:
        rows = db.execute(
            """
            SELECT id, name, description, parent_machine, phase_in_parent,
                   t_active_start, t_active_end, currency_index, payload
            FROM cards
            ORDER BY id
            """
        ).fetchall()
    except Exception as exc:  # noqa: BLE001 — surfaced as a trunk-level error
        raise TrunkError(f"cannot read the cards table: {exc}") from exc
    cols = (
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
    return [dict(zip(cols, row)) for row in rows]


def _material_index(digests: Sequence[digest_mod.CardDigest]) -> dict[str, Any]:
    """``{cards: {id: name}}`` — the cards this bundle put in front of the model.

    Plan §17.2 asks a ``HeadResult`` to carry enough provenance to render the
    disclosure levels without re-running anything; this is that record for the
    context half. Heads also use it as the vocabulary their symbolic
    verification vouches claims against
    (:func:`prime_radiant.trunk.prophecy.build_vocabulary`), which is why it is
    ids the model *saw* rather than ids the corpus *has*.
    """
    return {
        "cards": {d.id: (d.name or "") for d in digests[:MAX_MATERIAL_CARDS]},
    }


def _run_context_section(
    *,
    ref_year: int,
    pivot_year: int | None,
    register: str | None,
    hearer: str | None,
    manifest_hash: str | None,
    card_count: int,
    hindcast: HindcastPolicy | None = None,
) -> str:
    lines = [
        "RUN CONTEXT",
        f'- reference year ("now"): {ref_year}',
        f"- cards in corpus: {card_count}"
        + (" (filtered to the pivot year — see below)" if hindcast else ""),
    ]
    if manifest_hash:
        lines.append(f"- corpus manifest: sha256:{manifest_hash[:16]}…")
    if pivot_year is not None:
        lines.append(
            f"- pivot year: {pivot_year} — reason from the corpus as it stood at "
            f"{pivot_year}; treat later cards as not yet known."
        )
    if hindcast is not None:
        lines.append(
            "- hindcast filter: ON. The context and the query tools are both "
            f"restricted to what had begun by {hindcast.pivot_year}."
        )
    if register:
        lines.append(f"- register: {register}")
    if hearer:
        lines.append(f"- hearer: {hearer}")
    return "\n".join(lines)


def build_system_prompt(
    spec: HeadSpec, bundle: ContextBundle, **run_params: Any
) -> str:
    """Head prompt + assembled context — the system message ``ask`` sends.

    ``run_params`` (``register``, ``pivot_year``, ``hearer``) reach heads whose
    prompt is specialised per run — the story head builds a different prompt
    for each narrator. Heads with a static prompt ignore them.
    """
    return f"{spec.load_prompt(**run_params).rstrip()}\n\n{bundle.render()}\n"


__all__ = [
    "MAX_MATERIAL_CARDS",
    "ContextAssembler",
    "ContextBundle",
    "ContextSection",
    "DigestContextAssembler",
    "build_system_prompt",
]
