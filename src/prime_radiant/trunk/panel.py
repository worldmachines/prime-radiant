"""WS6 — panels of priors and branch maps (plan §11).

Plan §11 in full:

    Lens prompts (``phase-4-TODO-reasoning/prompts/lenses/``): Marxist,
    Hayekian, Latourian, Rao-ist, Braudelian (extendable). Any head accepts
    ``panel=[lenses]``; the harness runs the head once per lens, then a
    divergence-extraction pass clusters outputs into ``branches(question,
    branch[], lens_support[], divergence_points[])``. Divergence is the
    signal, per the PRD: *"the points where the future genuinely branches."*

Two things in that paragraph decide the design.

**A lens is a prior, not a character.** §11's list names thinkers; what the
lens actually does is commit the run to a *reading of history* — energy
decides, rules decide, the fringe decides — and then hold it for the whole
answer. So the six lenses here are named for their priors and carry their
lineage as metadata (``material`` is the Smil/DeLanda reading, ``positional``
the Braudel/Wallerstein one, ``mediational`` the Latourian one, ``insurgent``
the Rao-ist one). §11's character names still resolve, through
:data:`LENS_ALIASES`, so an older caller does not get an error where it used
to get a lens. A lens never changes the head, the tools, the corpus or the
citability rule — it changes only what the run treats as decisive, which is
exactly what makes the runs comparable.

**Divergence is the information.** Averaging N lens answers destroys the
thing the panel was run to find. So the synthesis pass does not summarise:
it extracts a consensus spine (what every lens had to concede) and a set of
**branch points**, each carrying which lens says what and — the load-bearing
field — a *discriminator*: the observable that would tell you which lens is
right. That is why every lens prompt ends by naming its own
``WHAT WOULD SHOW ME WRONG:`` observable; the synthesist is reading material
the lenses already produced rather than inventing tests.

**Faithfulness.** The synthesist is a model reading other models' prose, so
nothing it attributes is taken on trust. :func:`verify_panel` checks every
position against the text and the citations of the lens run it names:
verbatim quotation, paraphrase, attribution to the wrong lens, and pure
synthesis are told apart and labelled. Unattributable claims are kept and
marked, never silently dropped — a panel that quietly deleted its own
inventions would be less honest than one that shows them.

Budget: a panel ask costs one head run per lens plus one synthesis call, so
the lens count is capped by configuration (``panel.max_lenses``, default 4)
and an over-cap request is refused rather than silently truncated.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from . import config as trunk_config

# --------------------------------------------------------------------------- #
# The lens registry                                                            #
# --------------------------------------------------------------------------- #

#: Where the lens prompts live (plan §11, verbatim).
LENS_PROMPT_DIR = "phase-4-TODO-reasoning/prompts/lenses"

#: A panel of one has nothing to diverge from.
MIN_LENSES = 2

#: Default cap on lenses per panel — see ``panel.max_lenses`` in
#: ``conf/base/parameters.yml``. N lenses cost N+1 model calls.
DEFAULT_MAX_LENSES = 4

#: How much of each lens answer travels into the synthesis prompt.
DEFAULT_ANSWER_CHAR_BUDGET = 6_000


class PanelError(RuntimeError):
    """A panel request the trunk refuses (unknown lens, over cap, too few legs).

    ``ask`` re-raises it as ``TrunkError``; it exists separately so this
    module stays free of an import from :mod:`prime_radiant.trunk.api`.
    """


@dataclass(frozen=True)
class Lens:
    """One prior about what decides history."""

    key: str
    title: str
    #: One line, quoted into the synthesis prompt and the sidecar. It is the
    #: lens's whole claim, compressed — a reader who sees only this should be
    #: able to predict which way the lens will lean.
    prior: str
    #: Whose reading this is. Metadata, not prompt text: the lens argues from
    #: the corpus, never from an author's authority.
    lineage: str
    #: Repo-relative path of the prompt loaded into the system message.
    prompt_source: str

    def load_prompt(self, root: Path | str | None = None) -> str:
        """The lens's conditioning text, read from disk.

        Resolved against the **project root**, not against ``ask``'s ``root``
        argument — prompts are part of the checkout, like the head prompts
        (:meth:`prime_radiant.trunk.heads.HeadSpec.load_prompt`), while
        ``root`` points at wherever a given run keeps its data.
        """
        return _read_prompt(str(Path(root) if root else trunk_config.project_root()), self.prompt_source)


@lru_cache(maxsize=32)
def _read_prompt(root: str, source: str) -> str:
    path = Path(root) / source
    if not path.is_file():
        raise PanelError(
            f"lens prompt {source} is missing from the checkout at {root}"
        )
    return path.read_text(encoding="utf-8").strip()


LENSES: dict[str, Lens] = {
    "material": Lens(
        key="material",
        title="The material lens",
        prior="Energy and matter decide: a machine can only do what its "
        "throughput permits, and substitution costs time and plant.",
        lineage="Smil's energy accounting; DeLanda's material flows; Chaisson's "
        "energy rate density",
        prompt_source=f"{LENS_PROMPT_DIR}/material.md",
    ),
    "institutional": Lens(
        key="institutional",
        title="The institutional lens",
        prior="Rules and succession decide: a machine persists exactly as long "
        "as it can be written down, made legible and handed on.",
        lineage="North and Ostrom on rules; Scott on legibility; the corpus's "
        "own succession chains",
        prompt_source=f"{LENS_PROMPT_DIR}/institutional.md",
    ),
    "insurgent": Lens(
        key="insurgent",
        title="The insurgent lens",
        prior="The heretic machines decide: change arrives from what the "
        "incumbent's instruments do not count, and is invisible until it wins.",
        lineage="Rao's heretics and the Divergence-era vocabulary; the corpus's "
        "heretic_density and capture_resistance_index",
        prompt_source=f"{LENS_PROMPT_DIR}/insurgent.md",
    ),
    "cyclical": Lens(
        key="cyclical",
        title="The cyclical lens",
        prior="Secular cycles decide: something accumulates until it cannot be "
        "carried, and the discharge is scheduled by the stock, not by intent.",
        lineage="Turchin's secular cycles; Tainter's complexity returns; the "
        "ledger's integrable prime movers",
        prompt_source=f"{LENS_PROMPT_DIR}/cyclical.md",
    ),
    "positional": Lens(
        key="positional",
        title="The positional lens",
        prior="Position in the world-system decides: outcomes follow the "
        "core–periphery division of labour and the drift of the centre.",
        lineage="Wallerstein's world-systems; Braudel's hubs and gravitational "
        "weight; Sassen on expulsions",
        prompt_source=f"{LENS_PROMPT_DIR}/positional.md",
    ),
    "mediational": Lens(
        key="mediational",
        title="The mediational lens",
        prior="Obligatory passage points decide: power is being what everything "
        "must pass through, and change reopens a black box.",
        lineage="Latour's OPPs, black boxes and purification; DeLanda on coding",
        prompt_source=f"{LENS_PROMPT_DIR}/mediational.md",
    ),
}

#: Plan §11 named its lenses after thinkers. The lenses are priors now, so the
#: old names resolve onto the prior each thinker's reading commits to. The two
#: loose ones are recorded as loose: ``marxist`` lands on the materialist
#: prior (conditions decide) and ``hayekian`` on the institutional one (rules
#: and dispersed knowledge decide), which is the nearest honest mapping and
#: not a claim that either lens reproduces that thinker.
LENS_ALIASES: dict[str, str] = {
    "braudelian": "positional",
    "wallersteinian": "positional",
    "latourian": "mediational",
    "raoist": "insurgent",
    "rao-ist": "insurgent",
    "turchinite": "cyclical",
    "smilian": "material",
    "marxist": "material",
    "hayekian": "institutional",
}


def lens_names() -> list[str]:
    """Registered lens keys, in registry order."""
    return list(LENSES)


def resolve_lens(name: str) -> Lens:
    """Look up one lens by key or alias, or raise :class:`PanelError`."""
    key = (name or "").strip().lower().replace(" ", "_")
    key = LENS_ALIASES.get(key, key)
    lens = LENSES.get(key)
    if lens is None:
        raise PanelError(
            f"unknown lens {name!r}; registered lenses: {lens_names()} "
            f"(aliases: {sorted(LENS_ALIASES)})"
        )
    return lens


def resolve_panel(
    names: Sequence[str], *, max_lenses: int = DEFAULT_MAX_LENSES
) -> list[Lens]:
    """Validate a requested panel: known lenses, deduped, within the cap.

    Duplicates are dropped rather than refused — the same lens twice is the
    same prompt twice, so running it again would only spend budget — but the
    cap is enforced against the *deduplicated* panel and refused loudly, since
    exceeding it means paying for calls the caller did not intend.
    """
    resolved: list[Lens] = []
    for name in names or ():
        lens = resolve_lens(name)
        if lens.key not in {chosen.key for chosen in resolved}:
            resolved.append(lens)
    if len(resolved) < MIN_LENSES:
        raise PanelError(
            f"a panel needs at least {MIN_LENSES} distinct lenses "
            f"(got {len(resolved)}): divergence between one prior and itself "
            "is not a thing the trunk can extract"
        )
    cap = int(max_lenses)
    if len(resolved) > cap:
        raise PanelError(
            f"panel of {len(resolved)} lenses exceeds panel.max_lenses={cap}. "
            f"Each lens is a full head run, so this panel would cost "
            f"{len(resolved) + 1} model calls. Raise panel.max_lenses in "
            "conf/base/parameters.yml if that is intended."
        )
    return resolved


# --------------------------------------------------------------------------- #
# Lens conditioning of a head's system prompt                                  #
# --------------------------------------------------------------------------- #

_LENS_HEADER = "THE LENS YOU REASON THROUGH"

_LENS_FOOTER = """\
The lens changes what you treat as decisive. It changes nothing else: the \
head's instructions above still bind, every claim still needs its citation, \
and an honest "the corpus does not record this" is still a better answer than \
a confident invention. Do not mention the lens by name, do not write about \
having a lens, and do not hedge by gesturing at the other readings — another \
run is making their case, and the panel needs yours made as well as it can be \
made."""


def turn_budget_block(max_turns: int) -> str:
    """Tell a lens run how many turns it has (see :func:`lens_conditioned_prompt`)."""
    if max_turns <= 1:
        return (
            "YOUR TURN BUDGET\n\n"
            "This run has exactly ONE turn. Do not call tools — there is no "
            "second turn in which to read their results, and a turn spent on a "
            "tool call is the whole run. Answer now from the corpus index "
            "above, and cite with the inline [cite_machine:…] markers the head "
            "described: they are checked against the knowledge graph exactly "
            "as tool citations are, so an answer made this way is as citable "
            "as any other."
        )
    return (
        "YOUR TURN BUDGET\n\n"
        f"This run has {max_turns} turns and the last one must be the answer, "
        f"so at most {max_turns - 1} of them may end in tool calls. Gather what "
        "you actually need and then write; a run that spends its budget "
        "gathering produces no answer at all, which is worse than an answer "
        "built on fewer cards. Cite with the inline markers as you go."
    )


def lens_conditioned_prompt(
    system_prompt: str,
    lens: Lens,
    *,
    root: Path | str | None = None,
    max_turns: int | None = None,
) -> str:
    """``system_prompt`` plus the lens block, which goes last on purpose.

    The head's instructions and the packed corpus come first; the lens is the
    last thing the model reads before the question, because the prior has to
    survive sixty thousand characters of index without being buried by it.

    ``max_turns`` appends the run's turn budget. A lone run can afford to
    wander through several rounds of tool calls; a panel leg is one of N and
    its wandering is multiplied by N, so the budget is a fact the leg needs —
    a model blind to it spends every turn gathering and returns nothing, which
    is the one outcome a panel cannot use.
    """
    body = lens.load_prompt(root)
    parts = [f"{_LENS_HEADER} — {lens.title.upper()}", body, _LENS_FOOTER]
    if max_turns is not None:
        parts.append(turn_budget_block(int(max_turns)))
    return f"{system_prompt.rstrip()}\n\n" + "\n\n".join(parts) + "\n"


# --------------------------------------------------------------------------- #
# The synthesis pass                                                           #
# --------------------------------------------------------------------------- #

PANEL_SYNTHESIS_PROMPT = """\
You are the PANEL SYNTHESIST of the Prime Radiant — a civilizational machine \
simulator whose knowledge graph is a corpus of Machine Cards.

The same question has just been answered several times over that same corpus. \
Each answer was produced by an independent run holding a different LENS — a \
prior about what decides history. The runs did not see each other.

Your job is NOT to average them, rank them, or pick a winner. **The \
divergence is the information.** Where the lenses agree, the corpus is \
probably constraining the answer; where they split, the future genuinely \
branches, and your task is to make each branch sharp enough that a reader \
could later find out which side was right.

Produce two things, in this order.

FIRST — the prose, for a reader who stops here.

1. The consensus spine: what every lens had to concede, in two or three \
sentences. Say it plainly; do not pad it with what only one lens said.
2. The branch points: for each genuine divergence, one short paragraph \
stating what is at issue as a question, who says what, and how a reader would \
find out. Use the lens names. Two to four branch points is the right number; \
if the lenses genuinely did not diverge, say that instead of manufacturing a \
split.

Quote the lens runs. When you say a lens claims something, use its own words \
for the load-bearing clause. Never attribute to a lens something it did not \
say — if a point is your own reading across the runs, write it as your \
reading and do not put it in a lens's mouth.

SECOND — the structured block, for the machine.

After the prose write the marker `PANEL SIDECAR` on its own line, then one \
fenced JSON block, and nothing after it:

```json
{
  "consensus": [
    {"point": "one sentence every lens would sign",
     "lenses": ["<lens>", "<lens>"]}
  ],
  "branches": [
    {
      "question_point": "the thing at issue, phrased as a question",
      "positions": [
        {"lens": "<lens name exactly as given below>",
         "claim": "what this lens says about that question, one sentence",
         "quote": "a verbatim clause copied from that lens's answer",
         "cited": ["machine:some-card-id"]}
      ],
      "discriminator": "the observable that would settle it: what would be \
seen, in what direction, past what threshold, by what year"
    }
  ]
}
```

Rules for the block, which is checked against the runs afterwards:

- `lens` must be one of the lens names given below, spelled exactly.
- `quote` must be copied character-for-character from that lens's answer. If \
you cannot copy one, leave the field out rather than paraphrasing into it.
- `cited` may only contain card ids that appear in that lens's own answer or \
citation list. Ids you cannot find there will be rejected.
- Every branch needs positions from **at least two different lenses** — one \
lens talking to itself is not a branch.
- Every branch needs a `discriminator`, and a discriminator must be \
*observable*: a quantity, an event, a threshold, a date. "Time will tell" and \
"it depends on politics" are not discriminators. The lenses each ended their \
answers by naming what would show them wrong; those are your best raw \
material — prefer a discriminator that at least one lens already committed to.
- Keep the block honest about thinness: a branch you are not sure of is \
better omitted than padded.
"""

#: The marker the synthesis prompt asks for, and the key that identifies its
#: block among any other JSON the model prints.
_PANEL_MARKER_RE = re.compile(r"PANEL\s+SIDECAR", re.IGNORECASE)
_PANEL_BLOCK_KEY = "branches"


@dataclass
class LensRun:
    """One leg of the panel: a lens and the head result it produced."""

    lens: Lens
    result: Any  # HeadResult — typed loosely to keep this module api-free

    @property
    def key(self) -> str:
        return self.lens.key

    @property
    def text(self) -> str:
        return getattr(self.result, "text", "") or ""

    @property
    def cited_card_ids(self) -> list[str]:
        return list(getattr(self.result, "cited_card_ids", []) or [])


def render_lens_answers(
    legs: Sequence[LensRun], *, answer_char_budget: int = DEFAULT_ANSWER_CHAR_BUDGET
) -> str:
    """The lens answers as the synthesist sees them."""
    parts: list[str] = []
    for leg in legs:
        text = leg.text.strip()
        if len(text) > answer_char_budget:
            text = text[:answer_char_budget].rstrip() + "\n…[answer truncated]"
        cited = ", ".join(leg.cited_card_ids) or "(none)"
        parts.append(
            f"───── LENS: {leg.key} ─────\n"
            f"PRIOR: {leg.lens.prior}\n"
            f"CARDS THIS RUN CITED: {cited}\n\n"
            f"ANSWER:\n{text}"
        )
    return "\n\n".join(parts)


def synthesis_messages(
    question: str,
    legs: Sequence[LensRun],
    *,
    head: str,
    answer_char_budget: int = DEFAULT_ANSWER_CHAR_BUDGET,
) -> list[dict[str, Any]]:
    """The two-message conversation the divergence-extraction pass runs on."""
    roster = "\n".join(f"- {leg.key} — {leg.lens.prior}" for leg in legs)
    user = (
        f"QUESTION (asked of the {head} head, once per lens):\n{question.strip()}\n\n"
        f"THE LENSES ON THIS PANEL (use these names exactly):\n{roster}\n\n"
        f"{render_lens_answers(legs, answer_char_budget=answer_char_budget)}\n\n"
        "Now write the prose, then the PANEL SIDECAR block."
    )
    return [
        {"role": "system", "content": PANEL_SYNTHESIS_PROMPT},
        {"role": "user", "content": user},
    ]


def parse_panel_block(text: str) -> tuple[dict[str, Any] | None, str, str | None]:
    """Split the synthesist's output into ``(block, prose, reason)``."""
    from .blocks import parse_tagged_block

    return parse_tagged_block(
        text,
        marker=_PANEL_MARKER_RE,
        must_contain=_PANEL_BLOCK_KEY,
        missing_reason="no JSON object carrying 'branches' in the synthesis output",
    )


# --------------------------------------------------------------------------- #
# Faithfulness: is the synthesis actually quoting the runs?                    #
# --------------------------------------------------------------------------- #

_WORD_RE = re.compile(r"[a-z0-9_]+")

#: Words too common to be evidence that one text came from another.
_STOPWORDS = frozenset(
    """the a an and or of to in on at by for with from as is are was were be been
    being that this these those it its their there here which who whom whose what
    when while into over under above below between within without across after
    before more most less least very much many few first last one two three not
    no than then but also such same other another about against during until
    unless because however therefore they them then will would could should may
    might must can does did done have has had""".split()
)

#: Shared-token share of the claim that counts as paraphrase.
PARAPHRASE_RATIO = 0.55
#: …and the floor below which a ratio means nothing (short claims).
PARAPHRASE_MIN_SHARED = 4


def _normalise(text: Any) -> str:
    """Lowercase, markup-stripped, whitespace-collapsed — for quote matching."""
    lowered = re.sub(r"[`*_\"'“”‘’]+", "", str(text or "")).lower()
    return re.sub(r"\s+", " ", lowered).strip()


def _tokens(text: Any) -> set[str]:
    return {
        token
        for token in _WORD_RE.findall(_normalise(text))
        if len(token) >= 4 and token not in _STOPWORDS
    }


def support_score(claim: Any, source_text: str) -> float:
    """How much of ``claim``'s content vocabulary appears in ``source_text``.

    Containment over the claim, not Jaccard: a one-sentence claim drawn from a
    900-word answer shares a large share of *its own* tokens with the answer
    and a tiny share of the union, so Jaccard would call every honest
    paraphrase a fabrication.
    """
    claim_tokens = _tokens(claim)
    if not claim_tokens:
        return 0.0
    shared = claim_tokens & _tokens(source_text)
    if len(shared) < min(PARAPHRASE_MIN_SHARED, len(claim_tokens)):
        return 0.0
    return round(len(shared) / len(claim_tokens), 4)


def _quoted(quote: Any, source_text: str) -> bool:
    """Is ``quote`` a verbatim clause of ``source_text`` (modulo markup)?"""
    needle = _normalise(quote).strip(" .…")
    return len(needle) >= 20 and needle in _normalise(source_text)


def attribute_position(
    position: Mapping[str, Any], legs: Sequence[LensRun]
) -> dict[str, Any]:
    """Check one branch position against the lens run it names.

    Verdicts, in the order they are tried:

    ``quoted``
        the ``quote`` field really is a clause of that lens's answer;
    ``paraphrase``
        the claim's vocabulary is contained in that lens's answer;
    ``misattributed``
        it is not, but another lens on the panel does support it — the
        synthesist put a real claim in the wrong mouth;
    ``unattributable``
        no lens run says this. Kept and labelled: it is the synthesist's own
        reading, which the reader is entitled to see marked as such;
    ``unknown_lens``
        the position names a lens that did not run.
    """
    by_key = {leg.key: leg for leg in legs}
    named = str(position.get("lens") or "").strip().lower()
    claim = position.get("claim") or ""
    quote = position.get("quote")

    scores = {leg.key: support_score(f"{claim} {quote or ''}", leg.text) for leg in legs}
    others = [k for k, s in scores.items() if k != named and s >= PARAPHRASE_RATIO]

    if named not in by_key:
        verdict, supported_by = "unknown_lens", others
    elif quote and _quoted(quote, by_key[named].text):
        verdict, supported_by = "quoted", []
    elif scores.get(named, 0.0) >= PARAPHRASE_RATIO:
        verdict, supported_by = "paraphrase", []
    elif others:
        verdict, supported_by = "misattributed", others
    else:
        verdict, supported_by = "unattributable", []

    cited_raw = [c for c in (position.get("cited") or []) if isinstance(c, str)]
    vouched: list[str] = []
    rejected: list[str] = []
    allowed = set(by_key[named].cited_card_ids) if named in by_key else set()
    for card_id in cited_raw:
        (vouched if card_id in allowed else rejected).append(card_id)

    entry: dict[str, Any] = {
        "lens": named or None,
        "claim": str(claim).strip(),
        "cited": vouched,
        "attribution": verdict,
        "support_score": scores.get(named, 0.0),
    }
    if quote:
        entry["quote"] = str(quote).strip()
    if rejected:
        entry["cited_rejected"] = rejected
    if supported_by:
        entry["supported_by"] = supported_by
    return entry


#: A discriminator shorter than this is a gesture, not an observable.
MIN_DISCRIMINATOR_CHARS = 20


def verify_panel(
    parsed: Mapping[str, Any] | None, legs: Sequence[LensRun]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Verify the synthesist's block against the runs it claims to summarise.

    Returns ``(consensus, branches, faithfulness)``. Nothing is dropped for
    being unfaithful — every position and every consensus point survives with
    a verdict attached, because a panel that deleted the synthesist's
    inventions would hide exactly the failure mode this pass exists to expose.
    """
    parsed = parsed or {}
    known = {leg.key for leg in legs}

    consensus: list[dict[str, Any]] = []
    for item in parsed.get("consensus") or ():
        if isinstance(item, str):
            item = {"point": item}
        if not isinstance(item, Mapping):
            continue
        point = str(item.get("point") or "").strip()
        if not point:
            continue
        claimed = [
            str(name).strip().lower()
            for name in (item.get("lenses") or ())
            if isinstance(name, str)
        ]
        support = [leg.key for leg in legs if support_score(point, leg.text) >= PARAPHRASE_RATIO]
        consensus.append(
            {
                "point": point,
                "claimed_lenses": [name for name in claimed if name in known],
                "support": support,
                "attribution": (
                    "supported"
                    if len(support) >= MIN_LENSES
                    else ("single_lens" if support else "synthesis_only")
                ),
            }
        )

    branches: list[dict[str, Any]] = []
    for item in parsed.get("branches") or ():
        if not isinstance(item, Mapping):
            continue
        positions = [
            attribute_position(p, legs)
            for p in (item.get("positions") or ())
            if isinstance(p, Mapping)
        ]
        lenses_present = {
            p["lens"] for p in positions if p["lens"] in known and p["attribution"] != "unknown_lens"
        }
        discriminator = str(item.get("discriminator") or "").strip()
        branches.append(
            {
                "question_point": str(item.get("question_point") or "").strip(),
                "positions": positions,
                "discriminator": discriminator or None,
                "has_discriminator": len(discriminator) >= MIN_DISCRIMINATOR_CHARS,
                "is_divergence": len(lenses_present) >= MIN_LENSES,
            }
        )

    all_positions = [p for b in branches for p in b["positions"]]
    counts = {
        verdict: sum(1 for p in all_positions if p["attribution"] == verdict)
        for verdict in (
            "quoted",
            "paraphrase",
            "misattributed",
            "unattributable",
            "unknown_lens",
        )
    }
    total = len(all_positions)
    faithfulness = {
        "positions": total,
        **counts,
        "attributable_fraction": (
            round((counts["quoted"] + counts["paraphrase"]) / total, 4) if total else 0.0
        ),
        "cited_rejected": sorted(
            {c for p in all_positions for c in p.get("cited_rejected") or ()}
        ),
        "consensus_points": len(consensus),
        "consensus_supported": sum(
            1 for c in consensus if c["attribution"] == "supported"
        ),
        "consensus_synthesis_only": sum(
            1 for c in consensus if c["attribution"] == "synthesis_only"
        ),
        "branches_with_discriminator": sum(1 for b in branches if b["has_discriminator"]),
        "branches_that_diverge": sum(1 for b in branches if b["is_divergence"]),
    }
    return consensus, branches, faithfulness


# --------------------------------------------------------------------------- #
# Running the panel                                                            #
# --------------------------------------------------------------------------- #


@dataclass
class PanelOutcome:
    """Everything ``ask`` needs to build the panel's ``HeadResult``."""

    text: str
    cited_card_ids: list[str]
    trace: list[Any]
    panel_sidecar: dict[str, Any]
    turn_count: int
    stop_reason: str
    legs: list[LensRun] = field(default_factory=list)

    @property
    def first_leg(self) -> Any | None:
        return self.legs[0].result if self.legs else None


def _leg_entry(leg: LensRun) -> dict[str, Any]:
    """The §17 level-2 record for one lens: its answer and where it came from."""
    result = leg.result
    sidecar = getattr(result, "sidecar", {}) or {}
    return {
        "title": leg.lens.title,
        "prior": leg.lens.prior,
        "lineage": leg.lens.lineage,
        "text": leg.text,
        "cited_card_ids": leg.cited_card_ids,
        "trace_id": getattr(result, "trace_id", None),
        "trace_path": getattr(result, "trace_path", None),
        "atlas_view": sidecar.get("atlas_view"),
        "citation_log": sidecar.get("citation_log"),
        "turn_count": getattr(result, "turn_count", 0),
        "tool_calls": len(getattr(result, "trace", []) or []),
        "stop_reason": getattr(result, "stop_reason", None),
        "sidecar_keys": sorted(sidecar),
    }


def _answerless(result: Any) -> str | None:
    """Why this leg cannot join the panel, or ``None`` if it can.

    A run that hits its turn cap still returns a ``HeadResult`` — but its
    ``text`` is the trunk's own "no final answer" notice, not the lens's
    prose. Observed live on 2026-08-10: a one-turn leg spent its turn on a
    tool call, and the placeholder went to the synthesist as though it were
    the material lens speaking. A synthesist can then quote the trunk to
    itself, and the faithfulness pass would happily verify the quote. So a
    leg that produced no answer is a **failed** lens: its trace is kept and
    its id recorded, and the panel proceeds without it.
    """
    stop = getattr(result, "stop_reason", "final")
    text = (getattr(result, "text", "") or "").strip()
    if stop != "final":
        calls = len(getattr(result, "trace", []) or [])
        return (
            f"produced no answer: the run stopped at {stop} after {calls} tool "
            "calls, so its turn budget went on gathering"
        )
    if not text:
        return "produced no answer: the run ended with empty prose"
    return None


def run_panel(
    question: str,
    *,
    head: str,
    lenses: Sequence[Lens],
    leg_ask: Callable[[Lens], Any],
    synthesize: Callable[[list[dict[str, Any]]], str],
    max_lenses: int = DEFAULT_MAX_LENSES,
    answer_char_budget: int = DEFAULT_ANSWER_CHAR_BUDGET,
) -> PanelOutcome:
    """Run one head once per lens, then extract where the lenses branch.

    ``leg_ask`` runs the head under one lens and returns its ``HeadResult``;
    ``synthesize`` performs the single extra model call. Both are injected so
    this module needs neither the trunk's loop nor a provider.

    A leg that raises is recorded as a failed lens and the panel continues —
    losing one prior to a timeout should not throw away the others' work — but
    fewer than :data:`MIN_LENSES` surviving legs is a failed panel, because
    there is then nothing to diverge.
    """
    legs: list[LensRun] = []
    failures: list[dict[str, Any]] = []
    for lens in lenses:
        try:
            result = leg_ask(lens)
        except Exception as exc:  # noqa: BLE001 — recorded, not swallowed
            failures.append({"lens": lens.key, "error": f"{type(exc).__name__}: {exc}"})
            continue
        problem = _answerless(result)
        if problem:
            failures.append(
                {
                    "lens": lens.key,
                    "error": problem,
                    "trace_id": getattr(result, "trace_id", None),
                    "trace_path": getattr(result, "trace_path", None),
                }
            )
            continue
        legs.append(LensRun(lens=lens, result=result))

    if len(legs) < MIN_LENSES:
        detail = "; ".join(f"{f['lens']}: {f['error']}" for f in failures) or "none ran"
        raise PanelError(
            f"the panel needs {MIN_LENSES} completed lens runs to extract a "
            f"divergence; {len(legs)} completed. Failures: {detail}"
        )

    raw = synthesize(
        synthesis_messages(
            question, legs, head=head, answer_char_budget=answer_char_budget
        )
    )
    parsed, prose, parse_error = parse_panel_block(raw or "")
    consensus, branches, faithfulness = verify_panel(parsed, legs)

    if not prose:
        prose = (
            "(no synthesis prose — the panel synthesist emitted a structured "
            "block and no reading of it)"
        )

    cited: list[str] = []
    for leg in legs:
        for card_id in leg.cited_card_ids:
            if card_id not in cited:
                cited.append(card_id)

    trace: list[Any] = []
    for leg in legs:
        for record in getattr(leg.result, "trace", []) or []:
            tagged = record.model_copy(update={"lens": leg.key}) if hasattr(record, "model_copy") else record
            trace.append(tagged)

    leg_turns = sum(int(getattr(leg.result, "turn_count", 0) or 0) for leg in legs)
    panel_sidecar = {
        "head": head,
        "lenses": [
            {
                "key": leg.key,
                "title": leg.lens.title,
                "prior": leg.lens.prior,
                "lineage": leg.lens.lineage,
            }
            for leg in legs
        ],
        "requested": [lens.key for lens in lenses],
        "consensus": consensus,
        "branches": branches,
        "per_lens": {leg.key: _leg_entry(leg) for leg in legs},
        "failed_lenses": failures,
        "faithfulness": faithfulness,
        "synthesis": {
            "prose_chars": len(prose),
            "parse_error": parse_error,
            "raw_block": parsed,
        },
        "cost": {
            "lens_runs": len(legs),
            "model_calls": leg_turns + 1,
            "lens_turns": leg_turns,
            "synthesis_calls": 1,
            "max_lenses": int(max_lenses),
        },
    }
    return PanelOutcome(
        text=prose,
        cited_card_ids=cited,
        trace=trace,
        panel_sidecar=panel_sidecar,
        turn_count=leg_turns + 1,
        stop_reason="final" if parse_error is None else "synthesis_unparsed",
        legs=legs,
    )


def panel_lens_catalogue() -> list[dict[str, str]]:
    """The lens roster, for ``/api/health`` — so a UI is registry-driven."""
    return [
        {
            "key": lens.key,
            "title": lens.title,
            "prior": lens.prior,
            "lineage": lens.lineage,
        }
        for lens in LENSES.values()
    ]


__all__ = [
    "DEFAULT_ANSWER_CHAR_BUDGET",
    "DEFAULT_MAX_LENSES",
    "LENSES",
    "LENS_ALIASES",
    "LENS_PROMPT_DIR",
    "MIN_LENSES",
    "PANEL_SYNTHESIS_PROMPT",
    "Lens",
    "LensRun",
    "PanelError",
    "PanelOutcome",
    "attribute_position",
    "lens_conditioned_prompt",
    "lens_names",
    "panel_lens_catalogue",
    "parse_panel_block",
    "resolve_lens",
    "resolve_panel",
    "run_panel",
    "support_score",
    "synthesis_messages",
    "turn_budget_block",
    "verify_panel",
]
