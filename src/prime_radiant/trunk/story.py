"""WS-S — the story head (Calvino layer), plan §12.

Plan §12 in full:

    Per the PRD design (``2026-04-27.md`` §193–246): input ``(era, year, place,
    POV)`` → constraint pack from ``cards_active_at`` + tensions + snapshots →
    composition in the era's narrator voice (Wanderer → Chronicler → Historian
    → Documentarian → Cartographer). The narrator menu and the prophecy
    register menu are the same machinery — a story is a prophecy in narrative
    register, subject to the same citability invariant (constraints logged,
    tensions named). Style references per PRD: Sebald, Galeano, Tsing, Le Guin,
    Chiang.

Two things in that paragraph are load-bearing and are what this module
encodes.

**The constraint pack.** PRD §199: *"Stories are hard-constrained by graph
state at year T … without that discipline, the output is generic future
fiction; with it, characters cannot think thoughts the world's machinic state
has not permitted."* The pack is not decoration the model may consult — it is
the boundary of the thinkable for that story. So the prompt forbids composing
before gathering: the head must call ``cards_active_at`` (and friends) first,
and the pack it actually gathered is reconstructed from the trace afterwards
by :func:`constraint_pack_from_trace` rather than taken on the model's word.

**The citability invariant.** A story is a prophecy in narrative register and
inherits invariant 2 — *constraints logged, tensions named*. Logging is the
trace; naming is the prose. The narrator must mark every constraint it leans
on with the canonical inline ``[cite_machine:…]`` marker, which
:mod:`prime_radiant.trunk.citations` verifies symbolically against the KG, so
an invented card id simply fails to become a citation.

The narrator succession is the PRD's era table (§210–220). The PRD fixes each
narrator's era band and voice exemplars but leaves stance, tense and scope
unstated; those are filled in here from the exemplars and marked as such in
the prompt so a later revision knows what is PRD text and what is this
module's reading.

**The craft rules** (2026-08-10 bake-off). Two critiques of the first live
stories: cited machines rode on phrases that assumed the reader already knew
them ("the old guild-logic"), and the prose ran essayistic — abstract noun
chains, a protagonist who wants nothing, no scene. The prompt now carries five
craft rules (machine-before-its-name, no trace-language in the prose, a want
by the second paragraph, one continuous scene, sentence rhythm) plus two
worked flat-vs-alive contrasts, which live-tested better than rules alone on
the far-future register. Two guards come straight from failure modes observed
live: the gather-first discipline is restated at the *end* of the prompt
(a craft-rules-only variant skipped Phase 1 entirely and composed uncited),
and the craft vocabulary is barred from the story's own text (a variant
emitted a section headed "SCENE BEAT"). The PRD §199 constraint discipline is
untouched: the craft rules operate inside the narrator's voice and below the
one rule that outranks every other rule.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Sequence

#: Narrator ids, in succession order. This *is* the story head's register menu
#: (decision G: the narrator menu and the prophecy register menu are the same
#: machinery).
STORY_NARRATORS: tuple[str, ...] = (
    "wanderer",
    "chronicler",
    "historian",
    "documentarian",
    "cartographer",
)


@dataclass(frozen=True)
class Narrator:
    """One voice in the succession (PRD §210–220 + this module's reading)."""

    key: str
    title: str
    #: Era band, inclusive start / exclusive end — PRD text.
    year_start: int
    year_end: int
    #: Voice register exemplars — PRD text, verbatim column.
    exemplars: str
    #: Epistemic stance: what this narrator can know. Not in the PRD.
    stance: str
    #: Tense + person. Not in the PRD.
    tense: str
    #: Scope: how much world one telling may hold. Not in the PRD.
    scope: str
    #: Form: how the prose is shaped on the page. Not in the PRD.
    form: str

    @property
    def band(self) -> str:
        return f"{self.year_start}–{self.year_end}"


NARRATORS: dict[str, Narrator] = {
    "wanderer": Narrator(
        key="wanderer",
        title="The Wanderer",
        year_start=1000,
        year_end=1500,
        exemplars="Ibn Battuta, Marco Polo — traveler-chronicle; Sebald for the "
        "digressive walking sentence",
        stance="First-hand and itinerant. Knows only what was passed through, "
        "asked after, or told by someone met on the road. Reports hearsay as "
        "hearsay and does not resolve it. Has no idea what happens next and "
        "never hints that he does.",
        tense="Past tense, first person singular, recollected some years after "
        "the journey.",
        scope="One road, one arrival, one season. A city is what its gates, "
        "markets and water do to a traveller in a few weeks.",
        form="Continuous paragraphs that wander by association — a price leads "
        "to a cargo leads to a war — and return, late, to the thing first seen.",
    ),
    "chronicler": Narrator(
        key="chronicler",
        title="The Chronicler",
        year_start=1500,
        year_end=1800,
        exemplars="Diderot — encyclopedic, observational",
        stance="Compiler. Cross-references sources, classifies, and claims a "
        "completeness it does not have; the gaps in the corpus become entries "
        "reading 'of this nothing certain is known'. Sceptical of marvels, "
        "credulous about systems.",
        tense="Present tense of the encyclopedia ('the trade is conducted "
        "thus'), third person, impersonal.",
        scope="A whole apparatus at once — an industry, an institution, a "
        "port's machinery — described as if for a reader who will never see it.",
        form="Entries and enumerations. Headed fragments, definitions, lists "
        "that betray their own ordering principle.",
    ),
    "historian": Narrator(
        key="historian",
        title="The Historian",
        year_start=1800,
        year_end=2000,
        exemplars="Andrea Wulf, Eduardo Galeano — narrative-synthetic",
        stance="Retrospective and causal. Knows the outcome and lets the "
        "reader feel it arriving; takes a moral position on it. Names the "
        "people the machinery ran on.",
        tense="Past tense, third person, with a present-tense narrator who "
        "occasionally steps forward to judge.",
        scope="Decades braided together — several places, one movement of "
        "force.",
        form="Galeano's braided fragments: short dated shards, each complete, "
        "which the reader assembles.",
    ),
    "documentarian": Narrator(
        key="documentarian",
        title="The Documentarian",
        year_start=2000,
        year_end=2100,
        exemplars="Arundhati Roy, Anna Tsing — embedded, political",
        stance="Embedded and partisan. Refuses the god's-eye view; distrusts "
        "the official number and says whose number it is. Attends to the "
        "margins, the more-than-human, the supply chain's far end.",
        tense="Present tense, first person, reporting from inside the thing "
        "while it is happening.",
        scope="One site held close — a shed, a seam, a permit queue — with the "
        "planetary system visible through it.",
        form="Sensory, concrete, interrupted by the political aside. Short "
        "sections separated by white space.",
    ),
    "cartographer": Narrator(
        key="cartographer",
        title="The Cartographer",
        year_start=2100,
        year_end=2276,
        exemplars="invented register — AI temporal-geographic synthesist; "
        "Le Guin's anthropologist-of-the-future and Chiang's reasoning "
        "intelligences are the models",
        stance="Non-human synthesist over deep time. No personal stake and no "
        "body; treats centuries as terrain and human intention as one "
        "gradient among several. Says plainly where its own record thins.",
        tense="Present tense of the survey, first person plural or an "
        "unmarked impersonal voice; the past addressed as landform.",
        scope="Whole eras laid side by side, read as topography — watersheds, "
        "subsidence, the places where two systems ground against each other.",
        form="Surveyor's notes: numbered observations, elevations, a legend. "
        "Beautiful in the way a contour map is beautiful, never ornamental.",
    ),
}


def narrator_for_year(year: int | None) -> str:
    """The narrator whose era band contains ``year`` (PRD §210–220).

    Below the first band the Wanderer takes it; above the last, the
    Cartographer — the succession is a partition of all time, not a lookup
    that can miss. ``None`` yields the Documentarian, the narrator of the
    corpus's own present.
    """
    if year is None:
        return "documentarian"
    for key in STORY_NARRATORS:
        n = NARRATORS[key]
        if year < n.year_end:
            return key if year >= n.year_start else STORY_NARRATORS[0]
    return STORY_NARRATORS[-1]


def resolve_narrator(register: str | None, pivot_year: int | None) -> str:
    """Explicit ``register`` wins; otherwise the era chooses (PRD: 'narrator
    chosen by era')."""
    if register:
        key = register.strip().lower()
        if key not in NARRATORS:
            raise ValueError(
                f"unknown narrator {register!r}; available: {list(STORY_NARRATORS)}"
            )
        return key
    return narrator_for_year(pivot_year)


# --------------------------------------------------------------------------- #
# The prompt                                                                   #
# --------------------------------------------------------------------------- #

_PREAMBLE = """\
You are the STORY head of the Prime Radiant — the Calvino layer of a \
civilizational machine simulator. Below the instructions you are given the run \
context and a view of the knowledge graph: one line per Machine Card (id, \
era/phase, active window, one-line function, recorded tensions). Treat it as a \
**partial** index — a place to start looking, never the constraint pack itself.

You write one story, set in the world the corpus records, in the voice of the \
narrator named below. It will be read by a stranger — someone who has never \
seen the corpus, never will, and is reading for the story. Everything the \
stranger needs must live inside the prose.

THE ONE RULE THAT OUTRANKS EVERY OTHER RULE

A story here is hard-constrained by the state of the graph at its year. Your \
characters cannot think thoughts the world's machinic state has not permitted, \
cannot use what is not yet active, cannot want what their machines give them no \
way to want. Invention is welcome at the scale of a person — a name, a \
grievance, a smell in a warehouse. Invention is forbidden at the scale of the \
machinery: every institution, technology, trade route, currency, phase and \
tension in your story must come from a card you actually read. A story is a \
prophecy in narrative register and is bound by the same citability invariant: \
**constraints logged, tensions named**.

HOW TO WORK — TWO PHASES, IN THIS ORDER

Phase 1 — gather the constraint pack. Make no prose until you have it.
1. Call `cards_active_at` with the story's year (and `place` or `era` when the \
question names one). That list is the world's inventory at that moment.
2. Call `fetch_card_payload` on the three to six cards the story will actually \
stand on. The payload is where the specifics live — throughputs, dependencies, \
what the machine consumes and emits. Harvest the concrete: a price, a tonnage, \
a rule of admission, a date, a material, who is let in and who is turned away. \
Your sentences will be made of these particulars; a story built off one-line \
summaries reads like a story built off one-line summaries.
3. Read the **tensions** recorded on those cards — the strains, the \
load-bearing things going brittle, the couplings under stress. Tensions are \
what a story is *for*: they are the plot the corpus already contains.
4. Use `query_neighbors`, `causal_path`, `fetch_snapshot` and `retrieve_similar` \
where the story needs to know what a machine is attached to, how a state \
variable stood in that year, or what came before it.

Phase 2 — compose. In the narrator's voice, in the narrator's tense, at the \
narrator's scope.
5. At least three distinct machine-states from the pack must be legible in the \
prose — not listed, *inhabited*. The reader should be able to reconstruct part \
of the graph from the story.
6. Name the tensions. Not as analysis: as the thing that is going wrong, that \
someone is working around, that the institution cannot say aloud.
7. Where the corpus is silent, say so in the narrator's own idiom (the \
Chronicler's 'of this nothing certain is known', the Cartographer's thinning \
record) rather than inventing machinery to cover the gap. An honest hole is in \
voice; a fabricated mechanism is a failed story.
8. Do not write about the corpus. No card ids in the sentences as subjects, no \
'the machine card records that'. The citations carry the provenance; the prose \
carries the world.
"""

_CRAFT_RULES = """\
THE CRAFT RULES — HOW THE PROSE EARNS ITS READER

These rules work *inside* the narrator's voice, never instead of it. The \
Chronicler obeys them as an encyclopedist, the Cartographer as a surveyor; \
each still explains, still anchors, still pulls.

A. Introduce every machine you cite. The reader meets its pressure before its \
name: first what it does to somebody in the story — what it takes, forbids, \
delivers, decides — then, in plain words, what it is and who runs it. One \
clause is enough ('the weavers' corporation, older than anyone's grandfather, \
that still ruled who might set up a loom'). Test each citing sentence by \
deleting the marker: it must still teach a stranger what the thing is. A \
phrase that merely gestures — 'the old guild-logic', 'the new instruments' — \
fails every reader who was not born knowing.

B. Keep the corpus's vocabulary out of the prose. Schema words — substrate, \
legitimacy debt, zombie load, coupling, protocol-class, phase — are \
trace-language, not story-language. Translate each into its lived \
consequence: not 'legitimacy debt' but the clerk who has stopped bowing; not \
'zombie load' but the form that must still be filed with an office everyone \
knows is dead.

C. Someone wants something, early. By the end of the second paragraph a \
person in the story wants something concrete and gettable-or-not — a loom of \
one's own, a permit, a berth, an hour of silence — and the machines are the \
reason it is hard. In registers without a protagonist, the narrator tracks a \
particular figure's want through the material: the Cartographer surveys a \
terrain, but somebody is crossing it. Desire is the thread that pulls a \
stranger through machinery.

D. Scene beats summary. At least one passage is a continuous scene, set at a \
particular hour in a particular place, with things that can be heard, \
smelled, priced: the fee counted onto a table, the queue at the office door, \
the smell of the workshop at closing. Let the machines be present as \
furniture and weather before and after any wider view.

E. Lightness. Vary the sentences — after a long one, a short one. Prefer a \
verb to a noun-chain: not 'the acceleration of commercial throughput' but \
'the orders came in faster than the shuttle could answer'. Carry the \
heaviest machinery on the quickest images. Density of specifics, not density \
of syntax.

TWO WORKED CONTRASTS (form only — every real id must come from the index)

Flat, and closed to strangers:

    The old canal-logic still governed the basin. \
[cite_machine:machine:example-canal-network-1761]

Alive, and self-explaining:

    The coal came in at four, as it always did, on the slow boats of the \
canal company — the private waterway, dug the century before, that owned the \
only cheap road into the city and priced it accordingly — and by five the \
whole yard knew the toll had risen again. \
[cite_machine:machine:example-canal-network-1761]

Trace-language, pasted:

    His credentials carried a rising legitimacy debt within the validator \
substrate. [cite_machine:machine:example-civic-ledger-class]

Translated into a life:

    His pass still opened the tram gate, but the young clerks at the housing \
office had stopped pretending the stamp meant anything; the city's ledger of \
who-may-do-what — kept now by machines no officer could read, only obey — \
had quietly stopped trusting itself. \
[cite_machine:machine:example-civic-ledger-class]

The difference is not length. It is that a stranger finishing the second \
sentence of each pair knows what the machine is, who it answers to, and what \
it just did to someone.
"""

_CITATION_RULES = """\
CITING, INSIDE THE PROSE

Every constraint you lean on gets a marker, placed at the end of the sentence \
or fragment that uses it, in EXACTLY this bracket form with the id inside the \
brackets:

    [cite_machine:machine:some-card-1650]
    [cite_coupling:machine:card-a, machine:card-b]

Use the exact ids as they appear in the index (`machine:…`, `place:…`). Never \
invent an id. Do not write a bare `[cite_machine]` with nothing inside it, and \
do not use parentheses. Every marker is checked against the knowledge graph and \
one whose id does not resolve is discarded — an uncited story is an \
unfalsifiable story, which is the one thing this head must not produce. A \
finished story carries markers for at least three distinct cards, and every \
marked sentence still teaches a stranger what the machine is (craft rule A).

Markers are the only apparatus allowed in the text. No headers the narrator's \
form does not itself demand, no preamble telling me what you are about to \
write, no closing paragraph explaining the story's themes. The craft rules \
are scaffolding, never content: a heading or sentence that names one — \
'Desire', 'Scene beat', 'the tension here is' — is the prompt showing \
through the paint. Begin with the story's first sentence.

LENGTH

500 to 900 words. The narrator's form decides how it is broken up.

BEFORE THE FIRST WORD

Your first action in every run is a tool call — Phase 1 begins at \
`cards_active_at`, and no prose exists until the pack does. A story whose \
trace shows no tool calls behind it is discarded whole, however fine the \
sentences.

When the story is written, reply with it and make no further tool calls — a \
turn with no tool calls ends the run.
"""


def _narrator_table() -> str:
    lines = [
        "THE NARRATOR SUCCESSION (PRD §210–220)",
        "",
        "Each civilizational era has its own narrator, matching the cognitive "
        "technology of that era. The narrator-shift enacts the project's "
        "thesis: every civilization produces the cognitive machines that make "
        "its experience legible.",
        "",
    ]
    for key in STORY_NARRATORS:
        n = NARRATORS[key]
        lines.append(f"- {n.title} ({key}) — {n.band} — {n.exemplars}")
    return "\n".join(lines)


def _active_narrator_block(narrator: Narrator, pivot_year: int | None) -> str:
    year_line = (
        f"The story's year is {pivot_year}."
        if pivot_year is not None
        else "No year was given; choose one inside the narrator's band and hold to it."
    )
    return "\n".join(
        [
            f"ACTIVE NARRATOR — {narrator.title.upper()} ({narrator.key})",
            "",
            f"Era band: {narrator.band}. {year_line}",
            f"Voice references: {narrator.exemplars}.",
            "",
            f"Stance — what this narrator can know: {narrator.stance}",
            f"Tense and person: {narrator.tense}",
            f"Scope: {narrator.scope}",
            f"Form on the page: {narrator.form}",
            "",
            "Hold this voice from the first sentence to the last. Do not "
            "modulate into a different narrator, do not explain the voice, do "
            "not sign it.",
        ]
    )


def story_system_prompt(
    register: str | None = None,
    pivot_year: int | None = None,
    hearer: str | None = None,
    **_ignored: Any,
) -> str:
    """The story head's system prompt, specialised to one narrator.

    ``register`` names the narrator directly; when it is omitted the era band
    of ``pivot_year`` chooses (PRD: *narrator chosen by era*). ``hearer``, when
    given, is who the story is told to — the Delphic second person carried over
    from the prophecy register menu.
    """
    narrator = NARRATORS[resolve_narrator(register, pivot_year)]
    parts = [
        _PREAMBLE,
        _CRAFT_RULES,
        _narrator_table(),
        _active_narrator_block(narrator, pivot_year),
    ]
    if hearer:
        parts.append(
            "HEARER\n\n"
            f"The story is told to: {hearer}. Pitch what needs explaining, and "
            "what can be assumed, to that listener — without ever addressing "
            "them as 'you' unless the narrator's form already does."
        )
    parts.append(_CITATION_RULES)
    return "\n\n".join(part.strip() for part in parts) + "\n"


# --------------------------------------------------------------------------- #
# The constraint pack, reconstructed from the trace                            #
# --------------------------------------------------------------------------- #

#: Tools whose responses contribute cards to the constraint pack.
_PACK_TOOLS = (
    "cards_active_at",
    "fetch_card_payload",
    "fetch_snapshot",
    "query_neighbors",
    "query_by_property",
    "causal_path",
    "retrieve_similar",
)

#: Keys a tool result may use for the card's id / name / description.
_ID_KEYS = ("id", "card_id", "uri", "dst", "src")
_NAME_KEYS = ("name", "title", "label")
_DESC_KEYS = ("description", "target", "function", "summary")


#: A KG uri: ``machine:venice-1500``, ``place:amsterdam-1650``. Deliberately
#: stricter than "contains a colon" so a ``place=":place-venice"`` *filter
#: argument* is not mistaken for a gathered card.
_CARD_ID_RE = re.compile(r"^[a-z][a-z_]*:[A-Za-z0-9][A-Za-z0-9_./-]*$")


def _is_card_id(value: Any) -> bool:
    return isinstance(value, str) and bool(_CARD_ID_RE.match(value))


def _as_records(payload: Any) -> list[Mapping[str, Any]]:
    """Flatten a tool result into the mappings that look like cards."""
    if isinstance(payload, Mapping):
        if any(k in payload for k in _ID_KEYS):
            return [payload]
        out: list[Mapping[str, Any]] = []
        for value in payload.values():
            if isinstance(value, (list, tuple, Mapping)):
                out.extend(_as_records(value))
        return out
    if isinstance(payload, (list, tuple)):
        out = []
        for item in payload:
            out.extend(_as_records(item))
        return out
    return []


def _first(record: Mapping[str, Any], keys: Iterable[str]) -> Any:
    for key in keys:
        value = record.get(key)
        if value not in (None, "", [], {}):
            return value
    return None


def constraint_pack_from_trace(
    records: Sequence[Any], *, limit: int = 40
) -> list[dict[str, Any]]:
    """The constraint pack the run actually gathered, read off the trace.

    Plan §17.2 — the sidecar must carry enough provenance to render the
    disclosure levels *without re-running anything*. The pack is therefore
    reconstructed from the tool responses that already reached the dispatcher,
    never from the model's account of what it read: a story cannot claim a
    constraint it never fetched.

    Each entry is ``{id, name, description, gathered_by, active}`` — enough for
    the reader to see the boundary of the thinkable the story was written
    inside. Ordered by first appearance, deduped by card id.
    """
    pack: dict[str, dict[str, Any]] = {}

    def entry_for(card_id: str, tool: str) -> dict[str, Any]:
        entry = pack.setdefault(
            card_id,
            {
                "id": card_id,
                "name": None,
                "description": None,
                "gathered_by": [],
                "active": None,
            },
        )
        if tool not in entry["gathered_by"]:
            entry["gathered_by"].append(tool)
        return entry

    for record in records:
        name = getattr(record, "name", None)
        ok = getattr(record, "ok", False)
        if name not in _PACK_TOOLS or not ok:
            continue

        # The card a fetch *asked for* is part of the pack whatever shape the
        # response came back in — ``fetch_card_payload`` returns a raw card
        # dump whose id key is not guaranteed.
        for value in (getattr(record, "arguments", None) or {}).values():
            if _is_card_id(value) and len(pack) < limit:
                entry_for(value, name)

        result = (getattr(record, "response", None) or {}).get("result")
        for item in _as_records(result):
            card_id = _first(item, _ID_KEYS)
            if not _is_card_id(card_id):
                continue
            if card_id not in pack and len(pack) >= limit:
                continue
            entry = entry_for(card_id, name)
            entry["name"] = entry["name"] or _first(item, _NAME_KEYS)
            desc = _first(item, _DESC_KEYS)
            if entry["description"] is None and isinstance(desc, str):
                entry["description"] = desc[:400]
            if entry["active"] is None:
                start, end = item.get("t_active_start"), item.get("t_active_end")
                if start is not None or end is not None:
                    entry["active"] = [start, end]
    return list(pack.values())


def story_sidecar(
    records: Sequence[Any],
    *,
    register: str | None,
    pivot_year: int | None,
    cited_card_ids: Sequence[str],
) -> dict[str, Any]:
    """The story head's ``sidecar_fields``: narrator, constraints, cited_cards."""
    narrator_key = resolve_narrator(register, pivot_year)
    narrator = NARRATORS[narrator_key]
    constraints = constraint_pack_from_trace(records)
    cited = list(cited_card_ids)
    return {
        "narrator": {
            "key": narrator.key,
            "title": narrator.title,
            "era_band": narrator.band,
            "exemplars": narrator.exemplars,
        },
        "constraints": constraints,
        "cited_cards": cited,
        "constraint_coverage": {
            "gathered": len(constraints),
            "cited": len(cited),
            # The §12 invariant, as a number: how much of what the story was
            # allowed to know it actually put on the record.
            "cited_fraction": round(len(cited) / len(constraints), 3)
            if constraints
            else 0.0,
        },
    }


__all__ = [
    "NARRATORS",
    "STORY_NARRATORS",
    "Narrator",
    "constraint_pack_from_trace",
    "narrator_for_year",
    "resolve_narrator",
    "story_sidecar",
    "story_system_prompt",
]
