"""The Divergence Ledger (WS3) — a public, timestamped record of every
registered output and its fate.

Plan §8 (`docs/PLAN_TRUNK_AND_HEADS.md`): *the Second Foundation function*.
Three verdicts plus one holding state — ``RIGHT`` / ``WRONG`` /
``RENDERED_IRRELEVANT`` / ``PENDING`` — with Rao's characteristic failure
(prophesying about something that stopped mattering) made first-class.

Two halves, two files:

- :mod:`.register` seals an output into ``data/ledger/registry.jsonl``. Sealing
  is what makes a claim falsifiable; the §15.2 vault rule decides whether it is
  *published* or *vaulted*, but never whether it is sealed.
- :mod:`.review` judges due entries into ``data/ledger/verdicts.jsonl``, asks
  the §15.1 counterfactual-discriminator question at verdict time, and emits a
  ``miss_analysis`` for every ``WRONG`` — §15.4's primary learning input.

Both chains are append-only and self-verifying (:mod:`.chain`).

:mod:`.future` adds the two record kinds that point forward rather than back —
``emergence`` (a machine that does not exist yet, and what it forms on) and
``termination`` (a machine alive today, and the window in which it stops being
one). They seal through the same :func:`~.register.seal` door onto the same
chain; the module supplies their field shaping and the quality gate that decides
whether a candidate is judgeable enough to be sealed at all.

:mod:`.attribution` writes the addendum at ``data/ledger/attributions.jsonl`` —
a second append-only file that sources every trigger condition the seal left
unvouched. Sealed records cannot be edited (the chain covers their content), so
the attribution is a sidecar: it names the record a condition came from, binds
it to a corpus quantity where one honestly exists, and otherwise names the class
of real-world series that could watch it.

Re-exports are lazy (PEP 562). Both submodules are runnable with ``python -m``,
and eagerly importing them here would make the interpreter load each one twice
— once as ``prime_radiant.divergence.register``, once as ``__main__`` — which
Python warns about and which would give the two copies separate module state.

The ``review()`` and ``seal()`` *functions* are deliberately not both re-exported
here: ``review`` is also a submodule name, so ``from prime_radiant.divergence
import review`` would mean the function or the module depending on whether
anything had imported the submodule first. Import the pass as
``from prime_radiant.divergence.review import review``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

#: Public name → the submodule that defines it.
_EXPORTS: dict[str, str] = {
    "ChainReport": "chain",
    "verify_chain": "chain",
    "AttributionCorpus": "attribution",
    "attribution_summary": "attribution",
    "build_attributions": "attribution",
    "build_grounding_attributions": "attribution",
    "default_attributions_path": "attribution",
    "load_attribution_corpus": "attribution",
    "load_attributions": "attribution",
    "write_attributions": "attribution",
    "DEFAULT_PUBLISH_THRESHOLD": "register",
    "STATUS_PUBLISHED": "register",
    "STATUS_VAULTED": "register",
    "LedgerEntry": "register",
    "SealedRecord": "register",
    "load_sealed": "register",
    "seal": "register",
    "BANDS": "future",
    "EMERGENCE": "future",
    "TERMINATION": "future",
    "Band": "future",
    "GateResult": "future",
    "candidate_ref": "future",
    "emergence_entry": "future",
    "formation_chains": "future",
    "load_slate": "future",
    "quality_gate": "future",
    "slate_summary": "future",
    "termination_entry": "future",
    "PENDING": "review",
    "RENDERED_IRRELEVANT": "review",
    "RIGHT": "review",
    "WRONG": "review",
    "Outcome": "review",
    "ReviewReport": "review",
    "SalienceReading": "review",
    "VerdictRecord": "review",
    "judge": "review",
}

if TYPE_CHECKING:  # pragma: no cover - import-time typing only
    from .attribution import (
        AttributionCorpus,
        attribution_summary,
        build_attributions,
        build_grounding_attributions,
        default_attributions_path,
        load_attribution_corpus,
        load_attributions,
        write_attributions,
    )
    from .chain import ChainReport, verify_chain
    from .future import (
        BANDS,
        EMERGENCE,
        TERMINATION,
        Band,
        GateResult,
        candidate_ref,
        emergence_entry,
        formation_chains,
        load_slate,
        quality_gate,
        slate_summary,
        termination_entry,
    )
    from .register import (
        DEFAULT_PUBLISH_THRESHOLD,
        STATUS_PUBLISHED,
        STATUS_VAULTED,
        LedgerEntry,
        SealedRecord,
        load_sealed,
        seal,
    )
    from .review import (
        PENDING,
        RENDERED_IRRELEVANT,
        RIGHT,
        WRONG,
        Outcome,
        ReviewReport,
        SalienceReading,
        VerdictRecord,
        judge,
    )


def __getattr__(name: str) -> Any:
    module_name = _EXPORTS.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from importlib import import_module

    value = getattr(import_module(f".{module_name}", __name__), name)
    globals()[name] = value  # cache: subsequent lookups skip __getattr__
    return value


def __dir__() -> list[str]:
    return sorted(_EXPORTS)


__all__ = sorted(_EXPORTS)
