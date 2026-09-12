"""Head registry — name → prompt source + sidecar expectations.

Plan §2: *every head = a thin layer: prompt + judge rubric + eval harness.*
The trunk stays the same for all of them; a head contributes (a) a system
prompt, (b) which of ``register`` / ``pivot_year`` / ``hearer`` / ``panel``
are meaningful, and (c) the sidecar keys its output is expected to carry.

All four heads are implemented: **query** (WS0), **story** (WS-S, plan §12),
**prophecy** (WS5, plan §10 + §15) and **prediction** (plan §10 + §15.2 —
prophecy's dated, falsifiable sibling). The registry keeps
:attr:`HeadSpec.missing_dependency` because it is how a head that *is not* yet
built announces itself: ``ask`` and the WS5 tournament harness both read it,
and a future head registers here with its blocking workstream named rather
than raising a bare ``KeyError``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from .config import project_root
from .prediction import prediction_system_prompt
from .prophecy import (
    PROPHECY_REGISTERS,
    prophecy_system_prompt,
)
from .prophecy import (
    default_context_assembler as prophecy_context_assembler,
)
from .story import STORY_NARRATORS, story_system_prompt

QUERY_SYSTEM_PROMPT = """\
You are the QUERY head of the Prime Radiant — a civilizational machine \
simulator. Below the instructions you are given the run context and a view of \
the knowledge graph assembled for this question: usually one line per Machine \
Card (id, era/phase, active window, one-line function, recorded tensions), \
sometimes excerpts of the cards themselves. Treat it as a **partial** view — \
it is a starting point for the tools, never the whole corpus.

Your job: answer the user's question **from the knowledge graph**, and cite \
every claim.

How to work:
1. Locate relevant cards in the context you were given, then confirm and \
expand with tools before asserting anything. `query_neighbors`, \
`cards_active_at`, `query_by_property`, `causal_path` and `retrieve_similar` \
find cards; `fetch_card_payload` and `fetch_snapshot` give you the detail \
behind a single line.
2. Cite as you go. Every substantive claim in your final answer must be \
backed by a `cite_*` call made *before* you write it: `cite_machine` for a \
card, `cite_coupling` for a link between two cards, `cite_signal` for a \
numeric state variable, `cite_stress`, `cite_transition`, `cite_trace`, \
`cite_diffusion` for the corresponding claim shapes.
3. Use exact card ids as they appear in the index (`machine:...`, \
`place:...`). Never invent an id; if a card you want does not exist, say so \
plainly — an honest gap is a valid answer and is more useful than a guess.
4. Do not speculate about the future. Prediction and prophecy are other \
heads. You explain what the corpus records.

When you have cited what you need, reply with the answer in prose and make no \
further tool calls — a turn with no tool calls ends the run. Name the card ids \
you relied on inline so a reader can follow the citations.

In the final prose, mark each citation with EXACTLY this bracket form, ids \
inside the brackets: `[cite_machine:machine:some-card-1650]` for one card, \
`[cite_coupling:machine:card-a, machine:card-b]` for a link between two. Do \
not write a bare `[cite_machine]` without an id inside the brackets, and do \
not use parentheses. Every marker is checked against the knowledge graph; a \
marker whose id does not resolve is discarded.
"""


@dataclass(frozen=True)
class HeadSpec:
    """One output head's contract with the trunk."""

    name: str
    summary: str
    #: Built-in system prompt, or ``None`` when the prompt lives on disk.
    system_prompt: str | None = None
    #: Builds the prompt from the run's parameters, for heads whose prompt is
    #: specialised per run (the story head's narrator). Takes precedence over
    #: ``system_prompt`` / ``prompt_source`` and receives ``register``,
    #: ``pivot_year`` and ``hearer`` as keyword arguments.
    prompt_fn: Callable[..., str] | None = None
    #: Repo-relative path to the head's prompt file (drafted or planned).
    prompt_source: str | None = None
    #: Keys the head's ``HeadResult.sidecar`` is expected to carry.
    sidecar_fields: tuple[str, ...] = ()
    #: Optional ``ask()`` parameters this head actually reads.
    accepts: tuple[str, ...] = ()
    #: ``None`` when implemented; otherwise the blocking dependency, quoted in
    #: the NotImplementedError.
    missing_dependency: str | None = None
    #: Registers this head accepts, if it is register-conditioned.
    registers: tuple[str, ...] = field(default_factory=tuple)
    #: Builds this head's *default* context assembler when ``ask`` was given
    #: none (plan §16.4's ``ContextAssembler`` seam). The query and story heads
    #: leave it ``None`` and get the digest assembler; the prophecy head needs
    #: the ledger brief packed, which no tool can fetch, so it supplies its own.
    #: An assembler passed to ``ask`` always wins over this.
    context_assembler_fn: Callable[..., Any] | None = None
    #: Whether a ``pivot_year`` on this head means "filter the world to that
    #: year" (:mod:`prime_radiant.trunk.hindcast`) rather than merely "reason
    #: as of it". True for the prediction head, whose whole tournament is
    #: hindcasts; off elsewhere so the filter never turns on under a caller
    #: who did not ask for it — ``ask(hindcast=True)`` is the explicit opt-in.
    hindcast_default: bool = False

    @property
    def implemented(self) -> bool:
        return self.missing_dependency is None

    def load_prompt(self, **run_params: Any) -> str:
        """The head's system prompt (built per run, built-in, or read from disk).

        ``run_params`` carries the run's head parameters (``register``,
        ``pivot_year``, ``hearer``). Heads with a static prompt ignore them.
        """
        if self.prompt_fn is not None:
            return self.prompt_fn(**run_params)
        if self.system_prompt is not None:
            return self.system_prompt
        if self.prompt_source:
            path = project_root() / self.prompt_source
            if path.is_file():
                return path.read_text(encoding="utf-8")
            raise NotImplementedError(
                f"head {self.name!r}: prompt file {self.prompt_source} is missing"
            )
        raise NotImplementedError(f"head {self.name!r} has no system prompt")


HEADS: dict[str, HeadSpec] = {
    "query": HeadSpec(
        name="query",
        summary="Explain from the KG, cited (WS0).",
        system_prompt=QUERY_SYSTEM_PROMPT,
        sidecar_fields=("citations", "queries"),
        # ``panel`` is declared on every head: WS6 crosses a head with lenses
        # without changing it, so a head that cannot be panelled would be a
        # head the trunk cannot run the same way twice.
        accepts=("pivot_year", "panel"),
    ),
    "prediction": HeadSpec(
        name="prediction",
        summary="Dated, falsifiable forecast — claim, horizon, probability, "
        "discriminator — scored by the Opus prediction rubric (plan §15.2's "
        "dated sibling of the prophecy head).",
        prompt_fn=prediction_system_prompt,
        prompt_source="phase-4-TODO-reasoning/prompts/prediction-composer.md",
        # These are the field names ``prediction.finalize`` actually writes.
        # The pre-landing registry guessed ``claims`` / ``resolution_criteria``;
        # the built head speaks the judge rubric's vocabulary instead, so every
        # dimension in opus-prediction-judge.md §1 has a named place to look.
        sidecar_fields=(
            "claim",
            "machine_class",
            "horizon",
            "probability",
            "discriminator",
            "mechanism",
            "signals",
            "couplings",
            "not_expected",
            "tolerance_bands",
            "falsifiability",
        ),
        # No registers: prediction speaks one voice. ``panel`` stays declared
        # because WS6 will cross this head with lenses like any other.
        accepts=("pivot_year", "panel"),
        hindcast_default=True,
    ),
    "prophecy": HeadSpec(
        name="prophecy",
        summary="Conditional, trigger-based prophecy in one of six registers "
        "(decision G; plan §15's vault rule gates publication).",
        prompt_fn=prophecy_system_prompt,
        prompt_source="phase-4-TODO-reasoning/prompts/prophecy-composer.md",
        # §10 called the trigger set ``trigger_set``; §15.2 and the composer
        # spec v0.2 both settled on ``trigger_conditions``, which is also what
        # ``divergence.register.from_head_result`` reads. The later name wins.
        sidecar_fields=(
            "brief",
            "prime_movers",
            "tensions",
            "trigger_conditions",
            "armed_fraction",
            "window",
            "publication",
            "ontological_path",
            "reflexivity",
        ),
        accepts=("register", "pivot_year", "hearer", "panel"),
        registers=PROPHECY_REGISTERS,
        context_assembler_fn=prophecy_context_assembler,
    ),
    "story": HeadSpec(
        name="story",
        summary="Calvino layer: (era, year, place, POV) → narrated constraint pack.",
        prompt_fn=story_system_prompt,
        sidecar_fields=("constraints", "narrator", "cited_cards"),
        accepts=("register", "pivot_year", "hearer", "panel"),
        registers=STORY_NARRATORS,
    ),
}

#: Heads that can actually run today.
IMPLEMENTED_HEADS: tuple[str, ...] = tuple(
    name for name, spec in HEADS.items() if spec.implemented
)


def get_head(name: str) -> HeadSpec:
    """Look up a head by name, or raise ``ValueError`` listing the registry."""
    spec = HEADS.get((name or "").strip().lower())
    if spec is None:
        raise ValueError(
            f"unknown head {name!r}; registered heads: {sorted(HEADS)}"
        )
    return spec


def resolve_head(name: str) -> HeadSpec:
    """:func:`get_head`, but refuse heads whose dependencies aren't built.

    Raises ``NotImplementedError`` naming the missing workstream — the plan's
    phasing is the error message.
    """
    spec = get_head(name)
    if not spec.implemented:
        raise NotImplementedError(
            f"the {spec.name!r} head is not built yet: it depends on "
            f"{spec.missing_dependency}. Implemented heads: "
            f"{list(IMPLEMENTED_HEADS)}."
        )
    return spec


__all__ = [
    "HEADS",
    "IMPLEMENTED_HEADS",
    "PROPHECY_REGISTERS",
    "QUERY_SYSTEM_PROMPT",
    "STORY_NARRATORS",
    "HeadSpec",
    "get_head",
    "resolve_head",
]
