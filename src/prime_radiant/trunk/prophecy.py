"""WS5 — the prophecy head (plan §10, §15, §16, §17, §18.2).

The reason the rest of the system exists. ``ask(question, head="prophecy",
register=…)`` returns a **conditional, trigger-based** prophecy grounded in the
trunk: a pronouncement in one of six registers, plus a structured sidecar whose
trigger set, armed fraction and window block are what make it falsifiable.

Four commitments from the plan are encoded here, and each one shows up as code
rather than as a note in the prompt.

**Material comes from the trunk, not the model's imagination (§15.2, §16).**
The prophecy's raw material is the WS1 ledger — briefs, prime movers, tensions
— and the 17 tools cannot reach it: they query the KG (cards, edges,
snapshots), not the ledger tables. Material the model cannot fetch must be
*packed*, so :class:`ProphecyContextAssembler` selects one standing brief and
packs it, alongside a WS7 ontological path walked over the same corpus. Card
detail the tools *can* reach is still gathered by the model mid-run, exactly as
the story head does it. Pack what the tools cannot reach; gather what they can.

**The conditional shape (§15.2).** A prophecy is remembered causality — "if the
waters retreat, run for the hills". The prompt demands a trigger set over
observable signals and the model returns it in a fenced JSON block, which
:func:`parse_sidecar_block` reads off the output. Dated bands stay legal where
the register demands them, and a dated prophecy must then be *precisely wrong*
— falsifiably precise, with a counterfactual discriminator.

**Verify what can be verified symbolically (§15.2, invariant 2).** The model's
signals are *claims*. Each is checked against the material the run was actually
shown (ledger rows, packed cards) and the cards it fetched mid-run: a signal
that names a real tension, prime mover or card is **vouched**; one that names
nothing the corpus knows is kept in ``claimed_not_vouched`` rather than
dropped, because a claim the trunk cannot vouch for is information about the
prophecy, not noise. Arming is stricter still: the trunk *cannot* observe
whether a condition holds today (WS1's briefs leave ``currently_armed`` at
``None`` by construction), so the authoritative armed fraction counts only
corpus-backed arming — a brief trigger already marked armed, or a signal
vouched by a tension the ledger records as ``rupturing``. The model's own
claim is recorded beside it as ``claimed_armed_fraction`` and never gates
anything.

**The vault rule is a publication policy, not a gate on producing (§15.2,
§15.4).** Below the threshold the prophecy is still composed, still traced and
still sealable — it is simply marked ``published: false`` and labelled for what
it is: a watchlist, not a prediction. Sealing into the Divergence Ledger is an
explicit opt-in (``ask(..., seal=True)`` / ``--seal``), never automatic.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

# The armed-fraction publication threshold is imported from the Divergence
# Ledger rather than restated here, so the head and the seal cannot disagree:
# §15.2's policy number exists once in the project (open question 5).
from ..divergence.register import DEFAULT_PUBLISH_THRESHOLD

# NOTE ON IMPORTS: this module is imported by ``trunk.heads``, which
# ``trunk.context`` imports in turn. Importing ``trunk.context`` or
# ``prime_radiant.ontology`` at module level would therefore close an import
# cycle. Everything from those packages is imported lazily inside the functions
# that need it; keep it that way. (``divergence.register`` is safe: it reaches
# the trunk only through function-local imports.)

#: Registers offered by the prophecy head (decision G, plan §10).
PROPHECY_REGISTERS: tuple[str, ...] = (
    "seldon",
    "delphic",
    "visionary",
    "quatrain",
    "mcluhan",
    "toffler",
)

#: Era ids in succession order — used to break era-resolution ties toward the
#: later era (a year contested between two eras belongs to the succeeding one;
#: old machines outlive their era, which is what makes the counts tie).
ERA_ORDER: tuple[str, ...] = ("MM", "DM", "LM")

ERA_LABELS: dict[str, str] = {
    "MM": "Modernity (Dusk)",
    "DM": "Divergence (Day)",
    "LM": "Liveness (Dawn)",
}


# --------------------------------------------------------------------------- #
# The register menu                                                            #
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Register:
    """One prophetic voice.

    ``voice`` and ``form`` are the composer spec's own column
    (``phase-4-TODO-reasoning/prompts/prophecy-composer.md`` §Registers),
    quoted rather than paraphrased so the prompt and the spec cannot drift.
    The rest — the era band, whether the register may date its claims, and the
    length — is this module's reading, marked as such in the prompt.
    """

    key: str
    title: str
    voice: str
    form: str
    #: Year band this register is the default for. ``None`` = never a default.
    year_start: int | None = None
    year_end: int | None = None
    #: §15.2: "dated bands remain allowed where the register demands them".
    dated_allowed: bool = False
    #: Why this register owns this band. This module's reading, not the spec's.
    band_rationale: str = ""

    @property
    def band(self) -> str:
        if self.year_start is None:
            return "never the default — chosen deliberately"
        end = "…" if self.year_end is None else str(self.year_end)
        return f"{self.year_start}–{end}"


REGISTERS: dict[str, Register] = {
    "seldon": Register(
        key="seldon",
        title="Seldon",
        voice=(
            "Actuarial calm. Probability flows over populations of futures; "
            "crisis points and intervention windows; 'the Plan holds within "
            "tolerances.'"
        ),
        form="Numbers allowed, dates as bands. Three to six sentences.",
        year_start=2000,
        year_end=2100,
        dated_allowed=True,
        band_rationale=(
            "the corpus's own present, and the register the Prime Radiant is "
            "named for: the year a reader stands in is the year that wants "
            "probability flows rather than allegory"
        ),
    ),
    "delphic": Register(
        key="delphic",
        title="Delphic",
        voice=(
            "Second person, conditional, addressed to the hearer's position "
            "and momentum. A mirror: the pronouncement must read differently "
            "depending on the hearer's orientation (the Croesus property)."
        ),
        form="One breath long. One or two sentences, no more.",
        year_start=1500,
        year_end=1800,
        band_rationale=(
            "the era of chartered ventures and standing armies, whose "
            "characteristic question is asked by a particular person about a "
            "particular crossing — the oracle's conditional mirror"
        ),
    ),
    "visionary": Register(
        key="visionary",
        title="Visionary (Rao mode)",
        voice=(
            "Precise non sequiturs sprinkled over the horizon; salience bets; "
            "indifferent to coherence; happily FUD-ish. The register for "
            "negative and category-succession prophecies."
        ),
        form="Aphoristic paragraph or a short run of them. No narrative arc.",
        year_start=2100,
        year_end=None,
        band_rationale=(
            "past the corpus's edge, extrapolation is the failure mode "
            "(the Jetsons test); salience bets and category succession are "
            "the only honest moves that far out"
        ),
    ),
    "quatrain": Register(
        key="quatrain",
        title="Quatrain",
        voice=(
            "Nostradamus compression: allegorical, four lines, imagery "
            "carrying structure. The sidecar decodes which prime "
            "mover/tension each image binds to."
        ),
        form="Exactly four lines. No title, no gloss.",
        year_start=None,
        year_end=1500,
        band_rationale=(
            "before 1500 the era's own prophetic technology is allegorical "
            "compression; a memorable image is what survives to be checked"
        ),
    ),
    "mcluhan": Register(
        key="mcluhan",
        title="McLuhan",
        voice=(
            "Aphoristic probes. 'The medium is the message'-shaped inversions "
            "of the brief's tensions."
        ),
        form="One to two sentences each; two or three probes at most.",
        band_rationale=(
            "a probe is chosen, not defaulted into — it inverts a specific "
            "tension the asker already has in mind"
        ),
    ),
    "toffler": Register(
        key="toffler",
        title="Toffler",
        voice=(
            "Wave analysis. The brief's prime movers as a wave breaking over "
            "institutions; who surfs, who drowns; written for a mass reader."
        ),
        form="Two or three plain paragraphs.",
        year_start=1800,
        year_end=2000,
        band_rationale=(
            "the industrial era is the one that experienced itself as waves "
            "breaking over institutions, and wrote for a mass reader"
        ),
    ),
}


def register_for_year(year: int | None) -> str:
    """The register whose band contains ``year`` (this module's reading).

    The bands partition all of time so the lookup cannot miss: below the first
    band the quatrain takes it, above the last the visionary. ``None`` yields
    ``seldon``, the register of the corpus's own present.
    """
    if year is None:
        return "seldon"
    for key in PROPHECY_REGISTERS:
        reg = REGISTERS[key]
        if reg.year_start is None and reg.year_end is None:
            continue  # never a default (mcluhan)
        start = reg.year_start if reg.year_start is not None else -10**9
        end = reg.year_end if reg.year_end is not None else 10**9
        if start <= year < end:
            return key
    return "quatrain" if year < 1500 else "visionary"


def resolve_register(register: str | None, pivot_year: int | None) -> str:
    """Explicit ``register`` always wins; otherwise the era of ``pivot_year``."""
    if register:
        key = register.strip().lower()
        if key not in REGISTERS:
            raise ValueError(
                f"unknown register {register!r}; available: {list(PROPHECY_REGISTERS)}"
            )
        return key
    return register_for_year(pivot_year)


def register_source(register: str | None) -> str:
    """How the active register was chosen — recorded in the sidecar."""
    return "explicit" if register else "era_default"


# --------------------------------------------------------------------------- #
# The prompt                                                                   #
# --------------------------------------------------------------------------- #

_PREAMBLE = """\
You are the PROPHECY head of the Prime Radiant — a civilizational machine \
simulator. Below the instructions you are given the run context, a standing \
PROPHECY BRIEF assembled from the model's own ledger (prime movers, tensions, \
a window of leverage), and the ontological path that selected the material. \
That brief is your unit of work: you answer *briefs*, not coordinates. Do not \
answer a question the brief does not pose.

THE SHAPE OF A PROPHECY — THE RULE THAT OUTRANKS EVERY OTHER RULE

A prophecy here is **conditional**: if X, then Y. It is causality packaged to \
survive in memory — "if the waters retreat, run for the hills." Not a dated \
forecast, not a hedge. You state a **trigger set** of observable conditions \
drawn from the brief's rupture signals, prime-mover thresholds and state \
variables, and you say what follows when they hold. Bare dates are forbidden \
unless your register is one that dates its claims, and then the date must be \
**precise enough to be precisely wrong**: "a particular kind of revolution in \
China within twenty years", never a hedge that no future could falsify. If a \
prophecy would survive any future, it is not a prophecy — cut it.

WHAT THE PROPHECY MUST STAND ON

1. **Potentials with receipts, kinetics with wings.** Cash out at least one \
prime mover from the brief and touch at least one of its tensions. Past that \
anchor you have non-sequitur licence: the interesting cash-outs of a \
compounding potential are exactly the ones a tractable model would not \
produce. The cards are the launch pad, not the landing zone.
2. **Bet on salience, not events.** Say what the horizon will and will not \
*care about*. Negative prophecies ("by then, X is boring background") are \
first-class. Naming the category that succeeds a category — the "internet" to \
this corpus's "computers" — is the highest form.
3. **Name the window.** The brief carries a window of leverage: what marks it \
open, what intervention it makes unusually effective, what closes it, and what \
observable would separate "the intervention worked" from "it would have \
happened anyway". Use it, sharpen it, or say plainly which part the corpus \
cannot supply.
4. **Compress.** Aphoristic, pattern-matchable, memorable. Narrative coherence \
is not a goal. No hedging boilerplate: tolerance bands live in the sidecar, \
never in the pronouncement.
5. **Never** name a post-cutoff entity when a pivot year is set, and never \
address the judge, the reader of this prompt, or the machinery itself.

HOW TO WORK — TWO PHASES, IN THIS ORDER

Phase 1 — confirm the material. Make no pronouncement until you have.
- The brief names machines. Call `fetch_card_payload` on the two or three the \
prophecy will actually stand on, and `cards_active_at` / `query_neighbors` / \
`fetch_snapshot` / `causal_path` where you need to know what a machine is \
attached to or how a state variable stood. A prophecy composed off summary \
lines is a horoscope with citations.
- You may not fetch the ledger with a tool: the brief below is the ledger. \
Trust its prime movers, tensions and rupture signals as given.

Phase 2 — compose. The pronouncement in your register's voice, then the \
sidecar block. Nothing else: no headers, no preamble telling me what you are \
about to write, no closing paragraph explaining the prophecy.
"""

_CITATION_RULES = """\
CITING, INSIDE THE PRONOUNCEMENT

Every machine, institution or coupling you lean on gets a marker, placed at \
the end of the sentence or fragment that uses it, in EXACTLY this bracket \
form with the id inside the brackets:

    [cite_machine:machine:some-card-1650]
    [cite_coupling:machine:card-a, machine:card-b]

Use the exact ids as they appear in the brief and the corpus index \
(`machine:…`, `place:…`). Never invent an id. Every marker is checked against \
the knowledge graph and one whose id does not resolve is discarded — an \
uncited prophecy is an unmoored prophecy, which the judge hard-fails.
"""

_SIDECAR_RULES = """\
THE SIDECAR — REQUIRED, AND IT IS CHECKED

After the pronouncement, and separated from it, emit exactly one block in \
this form and nothing after it:

PROPHECY SIDECAR
```json
{
  "trigger_conditions": [
    {"signal": "<observable, quoted from or built on a rupture signal, a \
prime-mover threshold, or a named state variable>",
     "threshold": "<the value/state at which this trigger fires>",
     "currently_armed": false}
  ],
  "window": {
    "opening_signal": "<what marks the altered state>",
    "matched_intervention": "<the class of action the window makes unusually \
effective>",
    "closing_condition": "<what re-normalizes the system>",
    "counterfactual_discriminator": "<observable separating 'it worked' from \
'it would have happened anyway'>"
  },
  "cited_prime_movers": ["<prime mover ids or variable names from the brief>"],
  "cited_tensions": ["<tension ids from the brief>"],
  "negative_prophecy": false,
  "category_succession": null,
  "horizon_year": null,
  "tolerance_bands": "<what would count as this being right, and how wide>",
  "reflexivity_self_assessment": "<if this circulates: self-fulfilling, \
self-defeating, or tidal — and for whom>"
}
```

Rules for the sidecar, all of them load-bearing:

- **Three to eight trigger conditions.** Fewer is a hedge; more is a wish list.
- Every `signal` must name something the corpus knows: a tension's rupture \
signal, a prime mover's variable, or a machine by its id. Signals that name \
nothing the corpus can vouch for are recorded as unvouched claims against \
this prophecy — they are not silently dropped, and they do not help you.
- `currently_armed` is your reading of whether the condition **already holds \
today**. Answer honestly; the trunk re-derives the armed fraction from the \
ledger and will contradict you on the record if you inflate it.
- Quote the brief's own wording where a trigger is one of its rupture signals. \
An exact quotation is how the trunk matches your trigger to the ledger's.
"""


def _register_table() -> str:
    lines = [
        "THE REGISTER MENU (decision G, plan §10)",
        "",
        "A prophecy register is a form of address, not a decoration: the same "
        "brief in a different register is a different prophecy. Each maps to a "
        "narrator in the story head's succession — a story is a prophecy in "
        "narrative register.",
        "",
    ]
    for key in PROPHECY_REGISTERS:
        reg = REGISTERS[key]
        lines.append(f"- {reg.title} ({key}) — {reg.voice} {reg.form}")
    return "\n".join(lines)


def _active_register_block(reg: Register, pivot_year: int | None) -> str:
    if pivot_year is not None:
        year_line = (
            f"You are reasoning as of {pivot_year}. Treat everything the corpus "
            f"records after {pivot_year} as not yet known — no post-cutoff "
            "entities, no hindsight, no borrowed vocabulary from later cards."
        )
    else:
        year_line = (
            "No pivot year was set; reason from the corpus's reference year as "
            "given in the run context."
        )
    dated = (
        "This register may date its claims — dates as bands, and every band "
        "narrow enough to be wrong. A band no outcome could miss is worthless."
        if reg.dated_allowed
        else "This register may NOT date its claims. Conditional shape only: "
        "if X, then Y. A year in the pronouncement is a failure of this "
        "register, not a bonus."
    )
    return "\n".join(
        [
            f"ACTIVE REGISTER — {reg.title.upper()} ({reg.key})",
            "",
            f"Voice: {reg.voice}",
            f"Form: {reg.form}",
            f"Dating: {dated}",
            "",
            year_line,
            "",
            "Hold this register from the first word to the last. Do not "
            "modulate into another register, do not explain the voice, do not "
            "sign it.",
        ]
    )


def prophecy_system_prompt(
    register: str | None = None,
    pivot_year: int | None = None,
    hearer: str | None = None,
    **_ignored: Any,
) -> str:
    """The prophecy head's system prompt, specialised to one register.

    ``register`` names the register directly; when omitted the era band of
    ``pivot_year`` chooses (:func:`register_for_year`). ``hearer`` is the
    Delphic register's second person — who the pronouncement is addressed to.

    The instruction set is the composer spec
    (``phase-4-TODO-reasoning/prompts/prophecy-composer.md`` v0.2) rendered as
    a system prompt: same conditional shape, same trigger set / armed fraction
    / window contract, same register table.
    """
    reg = REGISTERS[resolve_register(register, pivot_year)]
    parts = [_PREAMBLE, _register_table(), _active_register_block(reg, pivot_year)]
    if hearer:
        parts.append(
            "HEARER\n\n"
            f"This prophecy is addressed to: {hearer}. It must read "
            "differently for this hearer than it would for anyone else — that "
            "difference is the Croesus property, and a pronouncement that "
            "would land identically on any listener has failed it."
        )
    parts.extend([_CITATION_RULES, _SIDECAR_RULES])
    return "\n\n".join(part.strip() for part in parts) + "\n"


# --------------------------------------------------------------------------- #
# Context assembly: the brief, packed                                          #
# --------------------------------------------------------------------------- #

#: Default grammar for the prophecy head. ``causal_chain`` *is* §15.3's
#: cyclical × eventful intersection expressed as a path — integrable prime
#: mover → machines it compounds in → coupling → loading tension → rupture
#: signal — which is exactly the shape a brief has.
DEFAULT_GRAMMAR = "causal_chain"

#: Characters reserved for the brief block before the path packer gets the
#: rest. The brief is the head's unit of work; it is never squeezed out.
BRIEF_CHAR_RESERVE = 7_000

#: Total context budget for a prophecy run.
DEFAULT_CHAR_BUDGET = 26_000

#: Most tensions rendered from one brief (a real brief carries up to ~75).
MAX_BRIEF_TENSIONS = 10

#: Tension phases, most-arming first — the render order and the arming rule.
_PHASE_RANK: dict[str, int] = {"rupturing": 0, "loading": 1, "latent": 2, "resolved": 3}


def era_at(db: Any, year: int | None) -> str | None:
    """The dominant era at ``year``, read off the corpus.

    Snapshots carry ``(era, phase, year_from, year_to)`` per card, so they are
    the corpus's own statement about which era a year belongs to. Ties break
    toward the *later* era: eras overlap because old machines outlive them, and
    a contested year belongs to the era succeeding into it.
    """
    if year is None:
        return None
    for sql, params in (
        (
            "SELECT era, count(*) FROM snapshots "
            "WHERE year_from <= ? AND (year_to IS NULL OR year_to >= ?) "
            "GROUP BY era",
            [year, year],
        ),
        (
            "SELECT parent_machine, count(*) FROM cards "
            "WHERE t_active_start <= ? AND (t_active_end IS NULL OR t_active_end >= ?) "
            "GROUP BY parent_machine",
            [year, year],
        ),
    ):
        try:
            rows = db.execute(sql, params).fetchall()
        except Exception:  # noqa: BLE001 — a thin corpus is a fact, not an error
            continue
        counts = {str(era): int(n) for era, n in rows if era}
        if counts:
            return max(
                counts,
                key=lambda era: (
                    counts[era],
                    ERA_ORDER.index(era) if era in ERA_ORDER else -1,
                ),
            )
    return None


def _load_rows(db: Any, table: str, json_cols: Iterable[str]) -> list[dict[str, Any]]:
    """Every row of a ledger table as dicts, JSON columns parsed. ``[]`` if absent."""
    try:
        cursor = db.execute(f'SELECT * FROM "{table}"')  # noqa: S608 — fixed names
        columns = [d[0] for d in cursor.description]
        rows = cursor.fetchall()
    except Exception:  # noqa: BLE001 — no ledger is a degradation, not a crash
        return []
    out: list[dict[str, Any]] = []
    for row in rows:
        record = dict(zip(columns, row))
        for column in json_cols:
            value = record.get(column)
            if isinstance(value, str) and value:
                try:
                    record[column] = json.loads(value)
                except json.JSONDecodeError:
                    pass
        out.append(record)
    return out


def _walked_keys(path_sidecar: Mapping[str, Any], bindings: Sequence[str]) -> set[str]:
    """Keys bound under ``bindings`` by any walked path (ledger row ids)."""
    keys: set[str] = set()
    for path in path_sidecar.get("paths") or []:
        for binding in path.get("bindings") or []:
            if binding.get("binding") in bindings and binding.get("key"):
                keys.add(str(binding["key"]))
    return keys


def select_brief(
    briefs: Sequence[Mapping[str, Any]],
    *,
    era: str | None,
    walked_movers: set[str] | None = None,
    walked_tensions: set[str] | None = None,
) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    """Choose the brief this run answers. Deterministic; returns (brief, why).

    Preference order, each step falling through to the next:

    1. a brief in the pivot year's era that the ontological path **also**
       walked (its prime mover or one of its tensions is bound by a path), so
       the packed path and the packed brief are talking about the same thing;
    2. the top-ranked brief in that era;
    3. the top-ranked brief overall (no era resolved, or none in that era).

    Rank is WS1's ``rank`` column — §15.3's integrable × loading ordering
    materialized — so "top-ranked" means "most likely to be a cycle crossing a
    threshold and triggering an event", not "first row".
    """
    if not briefs:
        return None, {"reason": "no briefs in this corpus", "era": era}
    ordered = sorted(briefs, key=lambda b: (b.get("rank") or 10**6, str(b.get("id"))))
    in_era = [b for b in ordered if era and str(b.get("era_phase") or "").startswith(f"{era}:")]

    if in_era and (walked_movers or walked_tensions):
        for brief in in_era:
            movers = set(brief.get("prime_movers") or [])
            tensions = set(brief.get("tensions") or [])
            if movers & (walked_movers or set()) or tensions & (walked_tensions or set()):
                return dict(brief), {
                    "reason": "top-ranked brief in the pivot era that the "
                    "ontological path also walked",
                    "era": era,
                    "aligned_with_path": True,
                }
    if in_era:
        return dict(in_era[0]), {
            "reason": "top-ranked brief in the pivot era; no walked path "
            "touched any brief in it",
            "era": era,
            "aligned_with_path": False,
        }
    return dict(ordered[0]), {
        "reason": (
            f"no brief for era {era!r}; fell back to the top-ranked brief overall"
            if era
            else "no era resolved for this pivot year; used the top-ranked brief"
        ),
        "era": era,
        "aligned_with_path": False,
    }


def _fmt(value: Any) -> str:
    """Compact rendering for the brief block; an absent number says so."""
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.4g}"
    return str(value)


def _clip(text: Any, limit: int) -> str:
    collapsed = " ".join(str(text or "").split())
    return collapsed if len(collapsed) <= limit else collapsed[: limit - 1] + "…"


def render_brief(
    brief: Mapping[str, Any],
    movers: Sequence[Mapping[str, Any]],
    tensions: Sequence[Mapping[str, Any]],
    *,
    era: str | None,
    allowance: int = BRIEF_CHAR_RESERVE,
) -> str:
    """The brief as the composer's input block (composer spec §Input)."""
    lines = [
        "PROPHECY BRIEF — this is the question you answer",
        "",
        f"brief: {brief.get('id')}",
        f"era/phase: {brief.get('era_phase')}"
        + (f"  ({ERA_LABELS.get(era, era)})" if era else ""),
        f"ledger rank: {brief.get('rank')}  "
        f"(WS1 ranks integrable prime movers paired with loading tensions first)",
        f"horizon options (years out): {brief.get('horizon_options')}",
        "",
        f"question: {_clip(brief.get('question'), 900)}",
        "",
        "PRIME MOVERS",
    ]
    for mover in movers:
        machines = list(mover.get("machine_ids") or [])
        lines.append(
            f"- {mover.get('id')} | variable: {mover.get('var')} | "
            f"trajectory: {mover.get('trajectory_class')} | "
            f"integrable: {'yes' if mover.get('integrable') else 'no'} | "
            f"confidence: {_fmt(mover.get('confidence'))}"
        )
        if mover.get("doubling_estimate") is not None:
            lines.append(f"    doubling ≈ {_fmt(mover['doubling_estimate'])} years")
        if mover.get("limit_estimate") is not None:
            lines.append(f"    declared bound: {_fmt(mover['limit_estimate'])}")
        if machines:
            lines.append(
                f"    compounds in: {', '.join(str(m) for m in machines[:8])}"
                + (f" (+{len(machines) - 8} more)" if len(machines) > 8 else "")
            )

    lines.extend(["", "TENSIONS (rupturing first, then loading — the plot the corpus already holds)"])
    if not tensions:
        lines.append("- none recorded for these machines; the brief stands on the mover alone")
    for tension in tensions:
        lines.append(
            f"- {tension.get('id')} [{tension.get('phase')}] {tension.get('kind')}: "
            f"{_clip(tension.get('claim'), 260)}"
        )
        if tension.get("rupture_signal"):
            lines.append(f"    rupture signal: {_clip(tension['rupture_signal'], 220)}")

    window = brief.get("window") or {}
    lines.extend(["", "WINDOW OF LEVERAGE (§15.1)"])
    for key in (
        "opening_signal",
        "matched_intervention",
        "closing_condition",
        "counterfactual_discriminator",
    ):
        value = window.get(key)
        lines.append(
            f"- {key}: {_clip(value, 300) if value else '— the corpus does not supply this; say so'}"
        )

    triggers = brief.get("trigger_conditions") or []
    lines.extend(["", f"TRIGGER CONDITIONS ALREADY ON THE LEDGER ({len(triggers)})"])
    for trigger in triggers[:8]:
        armed = trigger.get("currently_armed")
        state = {True: "ARMED", False: "not armed"}.get(armed, "arming unobserved")
        lines.append(
            f"- [{state}] ({trigger.get('kind')}) {_clip(trigger.get('condition'), 240)}"
        )
    if len(triggers) > 8:
        lines.append(f"- … {len(triggers) - 8} further ledger triggers not shown")
    lines.append(
        "Quote these where your trigger set uses them; the trunk matches your "
        "wording against the ledger's."
    )
    return "\n".join(lines)[:allowance]


_NO_BRIEF_BLOCK = """\
PROPHECY BRIEF — NONE AVAILABLE

This corpus carries no standing brief for you to answer ({reason}). The WS1
ledger — prime movers, tensions, windows of leverage — is not present or not
populated here.

Compose anyway, from the corpus index and the path below, and say plainly in
the sidecar that the prophecy stands on cards alone. Build your trigger set out
of observables the cards themselves record (a machine's stated throughput, a
coupling that would have to break, a phase that would have to turn). Do not
pretend to a brief you were not given.
"""


class ProphecyContextAssembler:
    """Ontological path + one standing brief, packed under a hard budget.

    Composes rather than replaces :class:`~prime_radiant.ontology.packer.PathContextAssembler`:
    the path packer picks the card slices and contributes ``ontological_path``
    to the sidecar (plan §16.2.4), and this assembler adds the one thing the
    walk cannot produce and the tools cannot fetch — the WS1 brief the
    prophecy answers.
    """

    def __init__(
        self,
        grammar: str = DEFAULT_GRAMMAR,
        *,
        char_budget: int = DEFAULT_CHAR_BUDGET,
        brief_reserve: int = BRIEF_CHAR_RESERVE,
        brief_id: str | None = None,
    ) -> None:
        self.grammar = grammar
        self.char_budget = int(char_budget)
        self.brief_reserve = min(int(brief_reserve), int(char_budget))
        self.brief_id = brief_id

    @property
    def name(self) -> str:
        return f"prophecy:{self.grammar}"

    def assemble(self, question: str, head: Any, db: Any, **kwargs: Any) -> Any:
        from ..ontology.packer import PathContextAssembler
        from .context import ContextBundle, ContextSection

        pivot_year = kwargs.get("pivot_year")
        inner = PathContextAssembler(
            self.grammar, char_budget=max(self.char_budget - self.brief_reserve, 1_000)
        )
        bundle = inner.assemble(question, head, db, **kwargs)
        path_sidecar = dict(bundle.sidecar.get("ontological_path") or {})

        era = era_at(db, pivot_year if pivot_year is not None else kwargs.get("ref_year"))
        briefs = _load_rows(
            db,
            "briefs",
            ("prime_movers", "tensions", "horizon_options", "window", "trigger_conditions"),
        )
        if self.brief_id:
            briefs = [b for b in briefs if str(b.get("id")) == self.brief_id] or briefs
        walked_movers = _walked_keys(path_sidecar, ("prime_mover",))
        walked_tensions = _walked_keys(path_sidecar, ("tension", "counter_tension"))
        brief, why = select_brief(
            briefs, era=era, walked_movers=walked_movers, walked_tensions=walked_tensions
        )

        sidecar: dict[str, Any] = dict(bundle.sidecar)
        sections = list(bundle.sections)

        # Ledger rows the run was shown: the brief's, plus whatever the walk
        # bound (those reach the model as card-slice facts, so a signal naming
        # one is grounded and must be vouchable).
        movers_by_id = {
            str(r["id"]): r for r in _load_rows(db, "prime_movers", ("machine_ids", "sources"))
        }
        tensions_by_id = {str(r["id"]): r for r in _load_rows(db, "tensions", ("machines",))}
        brief_movers = list((brief or {}).get("prime_movers") or [])
        brief_tensions = list((brief or {}).get("tensions") or [])

        rendered_movers = [movers_by_id[i] for i in brief_movers if i in movers_by_id]
        rendered_tensions = sorted(
            (tensions_by_id[i] for i in brief_tensions if i in tensions_by_id),
            key=lambda t: (_PHASE_RANK.get(str(t.get("phase")), 9), str(t.get("id"))),
        )[:MAX_BRIEF_TENSIONS]

        mover_rows = _merge_ledger_rows(
            movers_by_id, [str(m.get("id")) for m in rendered_movers], walked_movers
        )
        tension_rows = _merge_ledger_rows(
            tensions_by_id, [str(t.get("id")) for t in rendered_tensions], walked_tensions
        )
        material = _material_index(db, path_sidecar, mover_rows, tension_rows)

        if brief is None:
            # Say the brief is missing rather than leaving a hole where the
            # head's unit of work should be: without this the model reads a
            # prompt that promises a brief, finds none, and refuses.
            sections.insert(
                1 if sections and sections[0].name == "run_context" else 0,
                ContextSection(
                    name="prophecy_brief",
                    content=_NO_BRIEF_BLOCK.format(reason=why.get("reason", "unknown")),
                    source="ledger:briefs:absent",
                ),
            )
            sidecar.update(
                {
                    "brief": None,
                    "brief_selection": why,
                    "prime_movers": [_mover_entry(m) for m in mover_rows],
                    "tensions": [_tension_entry(t) for t in tension_rows],
                    "material_index": material,
                }
            )
            return ContextBundle(
                sections=tuple(sections),
                corpus_manifest_hash=bundle.corpus_manifest_hash,
                stats={**bundle.stats, "brief": None, "era": era},
                sidecar=sidecar,
            )

        block = render_brief(
            brief, rendered_movers, rendered_tensions, era=era, allowance=self.brief_reserve
        )
        brief_section = ContextSection(
            name="prophecy_brief",
            content=block,
            source=f"ledger:briefs:{brief.get('id')}",
        )
        # Right after the run context, before the path: the brief is the
        # question, the path is the evidence, and a reader of the prompt should
        # meet them in that order.
        insert_at = 1 if sections and sections[0].name == "run_context" else 0
        sections.insert(insert_at, brief_section)

        sidecar.update(
            {
                "brief": {
                    "id": brief.get("id"),
                    "question": brief.get("question"),
                    "era_phase": brief.get("era_phase"),
                    "rank": brief.get("rank"),
                    "horizon_options": brief.get("horizon_options"),
                    "window": brief.get("window"),
                    "trigger_conditions": brief.get("trigger_conditions"),
                    "armed_fraction": brief.get("armed_fraction"),
                },
                "brief_selection": why,
                "prime_movers": [_mover_entry(m) for m in mover_rows],
                "tensions": [_tension_entry(t) for t in tension_rows],
                "material_index": material,
            }
        )
        return ContextBundle(
            sections=tuple(sections),
            corpus_manifest_hash=bundle.corpus_manifest_hash,
            stats={**bundle.stats, "brief": brief.get("id"), "era": era},
            sidecar=sidecar,
        )


#: Cap on cards recorded in the material index (the vouching vocabulary).
_MAX_INDEX_CARDS = 160

#: Cap on ledger rows carried in the sidecar (brief's first, then walked).
_MAX_LEDGER_ROWS = 24


def _merge_ledger_rows(
    by_id: Mapping[str, Mapping[str, Any]],
    primary: Sequence[str],
    also: Iterable[str],
) -> list[dict[str, Any]]:
    """Brief rows first (in their order), then path-walked ones, deduped."""
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row_id in list(primary) + sorted(str(i) for i in also):
        row = by_id.get(str(row_id))
        if row is None or row_id in seen or len(out) >= _MAX_LEDGER_ROWS:
            continue
        seen.add(str(row_id))
        entry = dict(row)
        entry["in_brief"] = row_id in set(primary)
        out.append(entry)
    return out


def _mover_entry(mover: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "id": mover.get("id"),
        "var": mover.get("var"),
        "trajectory_class": mover.get("trajectory_class"),
        "integrable": bool(mover.get("integrable")),
        "doubling_estimate": mover.get("doubling_estimate"),
        "limit_estimate": mover.get("limit_estimate"),
        "confidence": mover.get("confidence"),
        "machine_ids": list(mover.get("machine_ids") or []),
        "in_brief": bool(mover.get("in_brief")),
    }


def _tension_entry(tension: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "id": tension.get("id"),
        "kind": tension.get("kind"),
        "phase": tension.get("phase"),
        "claim": tension.get("claim"),
        "rupture_signal": tension.get("rupture_signal"),
        "machines": list(tension.get("machines") or []),
        "in_brief": bool(tension.get("in_brief")),
    }


def _material_index(
    db: Any,
    path_sidecar: Mapping[str, Any],
    movers: Sequence[Mapping[str, Any]],
    tensions: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """The vocabulary a signal may be vouched against: what this run was shown.

    Deliberately *not* the whole corpus. A prophecy's triggers are checked
    against the material the run actually saw — bound path nodes, the brief's
    machines — plus, later, whatever the model fetched mid-run. Vouching
    against cards nobody put in front of the model would credit it for a
    coincidence.
    """
    ids: list[str] = [str(n) for n in (path_sidecar.get("bound_nodes") or [])]
    for mover in movers:
        ids.extend(str(m) for m in (mover.get("machine_ids") or []))
    for tension in tensions:
        ids.extend(str(m) for m in (tension.get("machines") or []))

    wanted: list[str] = []
    for card_id in ids:
        if card_id.startswith(("machine:", "place:", "path:")) and card_id not in wanted:
            wanted.append(card_id)
    wanted = wanted[:_MAX_INDEX_CARDS]

    names: dict[str, str] = {}
    if wanted:
        placeholders = ", ".join("?" for _ in wanted)
        try:
            rows = db.execute(
                f"SELECT id, name FROM cards WHERE id IN ({placeholders})",  # noqa: S608
                wanted,
            ).fetchall()
            names = {str(i): str(n or "") for i, n in rows}
        except Exception:  # noqa: BLE001 — a thin corpus just means fewer names
            names = {}
    return {"cards": names or {card_id: "" for card_id in wanted}}


def default_context_assembler(**kwargs: Any) -> ProphecyContextAssembler:
    """Factory used by the head registry when ``ask`` was given no assembler.

    The grammar is configuration (``prophecy.grammar``), not a constant:
    §16.3 makes "which grammar feels best" an empirical, user-judged question,
    so switching the head's default path must be a one-line config edit.
    """
    from . import config as trunk_config

    grammar = kwargs.get("grammar")
    if not grammar:
        block = trunk_config.load_params(kwargs.get("root")).get("prophecy") or {}
        grammar = (block.get("grammar") if isinstance(block, dict) else None) or DEFAULT_GRAMMAR
    return ProphecyContextAssembler(
        grammar=str(grammar),
        char_budget=int(kwargs.get("char_budget") or DEFAULT_CHAR_BUDGET),
        brief_id=kwargs.get("brief_id"),
    )


# --------------------------------------------------------------------------- #
# Reading the model's sidecar back                                             #
# --------------------------------------------------------------------------- #

#: The marker the prompt asks for, and the fenced block that follows it.
_SIDECAR_MARKER_RE = re.compile(r"PROPHECY\s+SIDECAR", re.IGNORECASE)
_FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)


def _balanced_object(text: str, start: int) -> str | None:
    """The JSON object starting at ``text[start] == '{'``, brace-balanced."""
    depth = 0
    in_string = False
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start : index + 1]
    return None


def _candidate_blocks(text: str) -> list[tuple[int, str]]:
    """``(start offset, JSON text)`` for every plausible sidecar block."""
    out: list[tuple[int, str]] = [(m.start(), m.group(1)) for m in _FENCE_RE.finditer(text)]
    for match in re.finditer(r"\{", text):
        block = _balanced_object(text, match.start())
        if block and "trigger_conditions" in block:
            out.append((match.start(), block))
    return out


def parse_sidecar_block(text: str) -> tuple[dict[str, Any] | None, str, str | None]:
    """Split the model's output into ``(sidecar, pronouncement, reason)``.

    The prompt asks for one fenced JSON block after a ``PROPHECY SIDECAR``
    marker; models put it in fenced or bare form, sometimes with prose after
    it. Every balanced ``{…}`` containing ``trigger_conditions`` is a
    candidate, the last parseable one wins, and the pronouncement is everything
    before the marker (or before the block when the marker is missing).

    ``reason`` is ``None`` on success and names the failure otherwise — an
    unparsed sidecar is a fact about the run, recorded, never guessed at.
    """
    text = text or ""
    candidates = _candidate_blocks(text)
    if not candidates:
        return None, text.strip(), "no JSON object carrying 'trigger_conditions' in the output"

    for start, block in reversed(candidates):
        try:
            parsed = json.loads(block)
        except json.JSONDecodeError:
            # Trailing commas are the one malformation worth forgiving: they
            # are a formatting slip, not a different claim.
            try:
                parsed = json.loads(re.sub(r",(\s*[}\]])", r"\1", block))
            except json.JSONDecodeError:
                continue
        if not isinstance(parsed, dict):
            continue
        marker = None
        for match in _SIDECAR_MARKER_RE.finditer(text[:start]):
            marker = match
        cut = marker.start() if marker else start
        return parsed, text[:cut].strip(), None

    return None, text.strip(), "the sidecar block was not valid JSON"


# --------------------------------------------------------------------------- #
# Symbolic verification of the trigger set                                     #
# --------------------------------------------------------------------------- #

_ID_RE = re.compile(
    r"\b((?:machine|place|path|instance|snapshot|coupling|cross_era|tn|pm|brief)"
    r":[A-Za-z0-9][A-Za-z0-9_.:/-]*)"
)

_WORD_RE = re.compile(r"[a-z0-9_]+")

#: Words too common to carry evidence of a match.
_STOPWORDS = frozenset(
    """the a an and or of to in on at by for with from as is are be been being
    that this these those it its their his her our your not no than then when
    while into over under above below between within without across after
    before more most less least very much many few first last one two three
    reaches exceeds falls rises drops above below during until unless""".split()
)


def _normalise(text: Any) -> str:
    """Lowercase, minus the markup a model wraps identifiers in.

    Underscores survive deliberately: ``zombie_persistence_index`` is the most
    distinctive thing a signal can name, and stripping the underscores would
    turn the corpus's state-variable names into unmatchable mush.
    """
    return re.sub(r"[`\"'*]+", "", str(text or "")).lower()


def _content_tokens(text: Any) -> set[str]:
    return {
        token
        for token in _WORD_RE.findall(_normalise(text))
        if len(token) >= 4 and token not in _STOPWORDS
    }


def _overlaps(left: Any, right: Any, *, min_shared: int = 3, ratio: float = 0.5) -> bool:
    """Containment-style text match: does one text quote enough of the other?

    Jaccard is the wrong measure here — a model quotes a *fragment* of a
    rupture signal inside a longer sentence, so the shared tokens are a large
    share of the shorter text and a small share of the union. Containment over
    the shorter side is what actually detects the quotation.
    """
    a, b = _content_tokens(left), _content_tokens(right)
    if not a or not b:
        return False
    shared = a & b
    return len(shared) >= min_shared and len(shared) / min(len(a), len(b)) >= ratio


@dataclass(frozen=True)
class Vocabulary:
    """What the run may vouch a signal against (§15.2's symbolic half)."""

    prime_movers: tuple[dict[str, Any], ...] = ()
    tensions: tuple[dict[str, Any], ...] = ()
    brief_triggers: tuple[dict[str, Any], ...] = ()
    cards: Mapping[str, str] = field(default_factory=dict)


def build_vocabulary(
    context_sidecar: Mapping[str, Any], records: Sequence[Any] = ()
) -> Vocabulary:
    """The vouching vocabulary: packed material + what the run fetched.

    Card ids the model pulled with ``fetch_card_payload`` and friends count as
    material too — the model saw them, so a signal naming one is grounded even
    though the packer did not choose it.
    """
    material = context_sidecar.get("material_index") or {}
    cards: dict[str, str] = dict(material.get("cards") or {})
    for record in records or ():
        if not getattr(record, "ok", False):
            continue
        for value in (getattr(record, "arguments", None) or {}).values():
            if isinstance(value, str) and value.startswith(("machine:", "place:", "path:")):
                cards.setdefault(value, "")
        result = (getattr(record, "response", None) or {}).get("result")
        for item in result if isinstance(result, list) else []:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                cards.setdefault(item["id"], str(item.get("name") or ""))
    brief = context_sidecar.get("brief") or {}
    return Vocabulary(
        prime_movers=tuple(context_sidecar.get("prime_movers") or []),
        tensions=tuple(context_sidecar.get("tensions") or []),
        brief_triggers=tuple((brief or {}).get("trigger_conditions") or []),
        cards=cards,
    )


def vouch_signal(signal: str, vocabulary: Vocabulary) -> dict[str, Any]:
    """Check one trigger signal against the corpus. Never raises, never drops.

    Returns ``{vouched, vouched_by, armed, armed_by}``:

    * **vouched** — the signal names something the corpus knows (a tension, a
      prime mover's variable, a card). Verification is of *reference*, not of
      truth: the trunk can say "this names a real tension", never "this will
      happen".
    * **armed** — the corpus itself says the condition already holds. Two
      grounds only: a ledger trigger already marked ``currently_armed``, or a
      tension the ledger records as ``rupturing`` (its rupture signal is
      observable *now*, which is precisely what arming means). A ``loading``
      tension is the opposite: the ledger's statement that it has *not* fired.
    """
    text = _normalise(signal)
    ids = set(_ID_RE.findall(str(signal or "")))

    # 1 — an exact ledger trigger quotation carries the ledger's own arming.
    for trigger in vocabulary.brief_triggers:
        condition = trigger.get("condition")
        if condition and _overlaps(text, condition):
            armed = trigger.get("currently_armed") is True
            return {
                "vouched": True,
                "vouched_by": f"brief_trigger:{trigger.get('source') or trigger.get('kind')}",
                "armed": armed,
                "armed_by": "brief_trigger" if armed else None,
            }

    # 2 — a tension, by id or by quotation of its claim / rupture signal.
    for tension in vocabulary.tensions:
        tension_id = str(tension.get("id") or "")
        hit = (tension_id and tension_id in ids) or _overlaps(
            text, tension.get("rupture_signal")
        ) or _overlaps(text, tension.get("claim"))
        if hit:
            rupturing = str(tension.get("phase")) == "rupturing"
            return {
                "vouched": True,
                "vouched_by": f"tension:{tension_id}",
                "armed": rupturing,
                "armed_by": f"tension_phase:rupturing:{tension_id}" if rupturing else None,
            }

    # 3 — a prime mover, by id or by its variable name.
    for mover in vocabulary.prime_movers:
        mover_id = str(mover.get("id") or "")
        var = str(mover.get("var") or "")
        if (mover_id and mover_id in ids) or (len(var) >= 4 and var.lower() in text):
            return {
                "vouched": True,
                "vouched_by": f"prime_mover:{mover_id or var}",
                "armed": False,
                "armed_by": None,
            }

    # 4 — a card, by id or by a distinctive name.
    for card_id, name in (vocabulary.cards or {}).items():
        if card_id in ids or (len(name) >= 8 and name.lower() in text):
            return {
                "vouched": True,
                "vouched_by": f"card:{card_id}",
                "armed": False,
                "armed_by": None,
            }

    return {"vouched": False, "vouched_by": None, "armed": False, "armed_by": None}


def verify_triggers(
    raw: Sequence[Any], vocabulary: Vocabulary
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Normalise + verify the model's trigger set.

    Returns ``(triggers, claimed_not_vouched)``. Every trigger keeps the
    model's own ``currently_armed`` claim under ``claimed_armed``; the
    authoritative ``currently_armed`` is the corpus-backed reading, which is
    the only one the vault rule reads.
    """
    triggers: list[dict[str, Any]] = []
    unvouched: list[dict[str, Any]] = []
    for index, item in enumerate(raw or ()):
        if isinstance(item, str):
            item = {"signal": item}
        if not isinstance(item, Mapping):
            continue
        signal = str(item.get("signal") or item.get("condition") or "").strip()
        if not signal:
            continue
        verdict = vouch_signal(signal, vocabulary)
        trigger = {
            "signal": signal,
            "threshold": item.get("threshold"),
            "claimed_armed": bool(item.get("currently_armed")),
            "currently_armed": bool(verdict["armed"]),
            "vouched": bool(verdict["vouched"]),
            "vouched_by": verdict["vouched_by"],
            "armed_by": verdict["armed_by"],
        }
        triggers.append(trigger)
        if not verdict["vouched"]:
            unvouched.append(
                {
                    "index": index,
                    "signal": signal,
                    "reason": "names no tension, prime mover or card in the "
                    "material this run was shown",
                }
            )
    return triggers, unvouched


def _fraction(count: int, total: int) -> float:
    return round(count / total, 4) if total else 0.0


# --------------------------------------------------------------------------- #
# The window, the precision check, the vault rule                              #
# --------------------------------------------------------------------------- #

_WINDOW_KEYS = (
    "opening_signal",
    "matched_intervention",
    "closing_condition",
    "counterfactual_discriminator",
)


def build_window(
    model_window: Any, brief_window: Any
) -> tuple[dict[str, Any], dict[str, str]]:
    """The §15.1 window block, model first and the brief as backstop.

    The brief's window is deterministic (WS1 derives it from the tension kind
    and the mover's declared bound); the model's is a reading of it. Where the
    model said nothing, the ledger's own answer stands rather than a hole, and
    ``provenance`` records which of the two each field came from.
    """
    window: dict[str, Any] = {}
    provenance: dict[str, str] = {}
    model = model_window if isinstance(model_window, Mapping) else {}
    brief = brief_window if isinstance(brief_window, Mapping) else {}
    for key in _WINDOW_KEYS:
        value = model.get(key)
        if isinstance(value, str) and value.strip():
            window[key] = value.strip()
            provenance[key] = "composer"
            continue
        fallback = brief.get(key)
        if isinstance(fallback, str) and fallback.strip():
            window[key] = fallback.strip()
            provenance[key] = "brief"
        else:
            window[key] = None
            provenance[key] = "missing"
    return window, provenance


def precision_check(
    triggers: Sequence[Mapping[str, Any]],
    window: Mapping[str, Any],
    sidecar: Mapping[str, Any],
    *,
    dated_allowed: bool,
) -> dict[str, Any]:
    """§15.3's "precise enough to be precisely wrong", as far as it is checkable.

    Not a semantic judgement — that is the Opus rubric's job. These are the
    structural preconditions of falsifiability: something to fire, a value to
    fire at, and a way to tell a hit from a coincidence.
    """
    failures: list[str] = []
    if len(triggers) < 3:
        failures.append(
            f"only {len(triggers)} trigger condition(s); §15.2 wants a set, not a hunch"
        )
    if not any(t.get("threshold") for t in triggers):
        failures.append("no trigger states the value or state at which it fires")
    if not window.get("counterfactual_discriminator"):
        failures.append(
            "no counterfactual discriminator: nothing separates 'it worked' "
            "from 'it would have happened anyway' (§15.1)"
        )
    if dated_allowed and not (sidecar.get("horizon_year") or sidecar.get("tolerance_bands")):
        failures.append(
            "a dating register with neither a horizon year nor a tolerance "
            "band — dated but not falsifiably dated"
        )
    return {"precisely_wrong": not failures, "failures": failures}


def apply_vault_rule(
    *,
    triggers: Sequence[Mapping[str, Any]],
    armed_fraction: float,
    threshold: float,
    shape: str,
) -> dict[str, Any]:
    """The §15.2 publication decision, plus §15.4's plain statement of failure."""
    if shape == "dated":
        return {
            "published": True,
            "shape": shape,
            "armed_fraction": armed_fraction,
            "publish_threshold": threshold,
            "gap": 0.0,
            "armed": 0,
            "trigger_count": 0,
            "rule": "not_applicable:dated",
            "reason": (
                "a dated claim states no trigger set, so the vault rule has no "
                "input; it publishes on its review date alone"
            ),
        }
    armed = sum(1 for t in triggers if t.get("currently_armed"))
    published = bool(triggers) and armed_fraction >= threshold
    return {
        "published": published,
        "shape": shape,
        "armed_fraction": armed_fraction,
        "publish_threshold": threshold,
        "gap": 0.0 if published else round(threshold - armed_fraction, 4),
        "armed": armed,
        "trigger_count": len(triggers),
        "rule": "applied",
        "reason": (
            f"{armed} of {len(triggers)} trigger conditions are corpus-backed "
            f"as holding ({armed_fraction:.2f} ≥ {threshold:.2f}): the vault opens"
            if published
            else (
                "no trigger conditions survived verification, so nothing can arm"
                if not triggers
                else f"{armed} of {len(triggers)} trigger conditions are "
                f"corpus-backed as holding ({armed_fraction:.2f} < "
                f"{threshold:.2f}): the vault stays shut"
            )
        ),
    }


def watchlist_notice(publication: Mapping[str, Any]) -> str:
    """§15.4's plain statement. An unarmed prophecy is a watchlist, not a prediction."""
    armed = publication.get("armed", 0)
    total = publication.get("trigger_count", 0)
    return "\n".join(
        [
            "── WATCHLIST, NOT A PREDICTION ──",
            f"Armed fraction {publication.get('armed_fraction', 0.0):.2f} is below "
            f"the publication threshold {publication.get('publish_threshold', 0.0):.2f} "
            f"({armed} of {total} trigger conditions are corpus-backed as holding).",
            "Under the vault rule (plan §15.2) this prophecy is not published. "
            "It is a watchlist: the conditions above are what to watch for, and "
            "the pronouncement is what to expect once enough of them hold. "
            "Read it as a standing question, not as a forecast.",
        ]
    )


# --------------------------------------------------------------------------- #
# The head's finalize step                                                     #
# --------------------------------------------------------------------------- #


def finalize(
    text: str,
    *,
    records: Sequence[Any] = (),
    register: str | None = None,
    pivot_year: int | None = None,
    hearer: str | None = None,
    cited_card_ids: Sequence[str] = (),
    context_sidecar: Mapping[str, Any] | None = None,
    publish_threshold: float = DEFAULT_PUBLISH_THRESHOLD,
    append_notice: bool = True,
) -> tuple[str, dict[str, Any]]:
    """Turn one raw head output into ``(final text, prophecy sidecar)``.

    Pure over its inputs — no DB, no clock, no network — so the sidecar can be
    rebuilt from a stored run exactly as §17.2 requires, and so the tests can
    drive it without a corpus.
    """
    context_sidecar = dict(context_sidecar or {})
    key = resolve_register(register, pivot_year)
    reg = REGISTERS[key]

    parsed, pronouncement, parse_error = parse_sidecar_block(text)
    parsed = parsed or {}
    if not pronouncement:
        # A sidecar with no prose in front of it is a failure worth stating:
        # the structured half is still usable, but there is no prophecy.
        pronouncement = (
            "(no pronouncement — the composer emitted a sidecar block and no prose)"
        )
    vocabulary = build_vocabulary(context_sidecar, records)

    triggers, unvouched = verify_triggers(parsed.get("trigger_conditions") or [], vocabulary)
    # Fall back to the ledger's own trigger set when the composer gave none:
    # the brief is trunk-derived material, so a prophecy with an unparsed
    # sidecar is still anchored to conditions rather than to nothing.
    trigger_source = "composer"
    if not triggers:
        brief = context_sidecar.get("brief") or {}
        ledger_triggers, _ = verify_triggers(
            [
                {
                    "signal": t.get("condition"),
                    "threshold": None,
                    "currently_armed": t.get("currently_armed"),
                }
                for t in (brief.get("trigger_conditions") or [])[:8]
            ],
            vocabulary,
        )
        if ledger_triggers:
            triggers = ledger_triggers
            trigger_source = "brief_fallback"

    armed_fraction = _fraction(sum(1 for t in triggers if t["currently_armed"]), len(triggers))
    claimed_fraction = _fraction(
        sum(1 for t in triggers if t.get("claimed_armed")), len(triggers)
    )
    vouched_fraction = _fraction(sum(1 for t in triggers if t["vouched"]), len(triggers))

    window, window_provenance = build_window(
        parsed.get("window"), (context_sidecar.get("brief") or {}).get("window")
    )
    shape = "dated" if (not triggers and reg.dated_allowed) else "conditional"
    publication = apply_vault_rule(
        triggers=triggers,
        armed_fraction=armed_fraction,
        threshold=float(publish_threshold),
        shape=shape,
    )
    precision = precision_check(triggers, window, parsed, dated_allowed=reg.dated_allowed)
    if parse_error:
        # A prophecy whose structured half had to be reconstructed from the
        # ledger is not a *precise* prophecy, whatever its trigger count says.
        precision["failures"].insert(0, f"no composer sidecar was parsed: {parse_error}")
        precision["precisely_wrong"] = False

    notice = None if publication["published"] else watchlist_notice(publication)
    publication["notice"] = notice
    final_text = pronouncement
    if notice and append_notice and pronouncement:
        final_text = f"{pronouncement}\n\n{notice}"

    horizon = parsed.get("horizon_year")
    sidecar: dict[str, Any] = {
        "register": key,
        "register_source": register_source(register),
        "register_profile": {
            "title": reg.title,
            "band": reg.band,
            "dated_allowed": reg.dated_allowed,
            "band_rationale": reg.band_rationale,
        },
        "pronouncement": pronouncement,
        "trigger_conditions": triggers,
        "trigger_source": trigger_source,
        "armed_fraction": armed_fraction,
        "claimed_armed_fraction": claimed_fraction,
        "vouched_fraction": vouched_fraction,
        "claimed_not_vouched": unvouched,
        "window": window,
        "window_provenance": window_provenance,
        "publication": publication,
        "published": publication["published"],
        "precision": precision,
        "shape": shape,
        "composer_sidecar": parsed or None,
        "composer_sidecar_error": parse_error,
        "reflexivity": parsed.get("reflexivity_self_assessment"),
        "tolerance_bands": parsed.get("tolerance_bands"),
        "negative_prophecy": bool(parsed.get("negative_prophecy")),
        "category_succession": parsed.get("category_succession"),
        "horizon_year": int(horizon) if isinstance(horizon, (int, float)) else None,
        "cited_cards": list(cited_card_ids),
    }
    if hearer:
        sidecar["hearer"] = hearer
    return final_text, sidecar


# --------------------------------------------------------------------------- #
# Sealing (explicit opt-in — never automatic)                                  #
# --------------------------------------------------------------------------- #


def horizon_year_for(result: Any, *, default_horizon: int = 10) -> int:
    """The year a prophecy comes up for review.

    Order: the composer's own ``horizon_year``; else the brief's shortest
    horizon option added to the pivot year; else ``default_horizon`` years out
    from the pivot. A prophecy with no review date can never be judged, which
    would defeat the ledger, so this never returns ``None``.
    """
    sidecar = dict(getattr(result, "sidecar", None) or {})
    horizon = sidecar.get("horizon_year")
    if isinstance(horizon, (int, float)) and int(horizon) > 1000:
        return int(horizon)
    base = sidecar.get("pivot_year") or date.today().year
    options = ((sidecar.get("brief") or {}).get("horizon_options")) or []
    offsets = [int(o) for o in options if isinstance(o, (int, float))]
    return int(base) + (min(offsets) if offsets else default_horizon)


def seal_prophecy(
    result: Any,
    *,
    entry_id: str | None = None,
    review_date: str | None = None,
    registry_path: Path | str | None = None,
    publish_threshold: float | None = None,
    root: Path | str | None = None,
    now: Any = None,
    allow_duplicate: bool = False,
    require_grounded: bool = True,
) -> Any:
    """Seal a prophecy run into the Divergence Ledger (WS3, plan §8 + §18.2).

    Explicit by construction: nothing in :func:`prime_radiant.trunk.api.ask`
    calls this unless the caller passed ``seal=True``. The vault rule decides
    *visibility* (``published`` vs ``vaulted``), never whether the seal happens
    — §15.4 forbids burying an entry because it looked weak.

    The sealed record carries the run's ``atlas_view`` (§18.2), so a reader can
    open the map at the constellation the prophecy was arrived at from, years
    later, without the trace.

    ``require_grounded`` refuses one specific case: a run that produced neither
    a citation nor a sidecar of its own. That is not a weak prophecy — it is
    the trunk's own "the head produced no final answer" placeholder, or a
    refusal, and sealing it would put a claim in the ledger that nobody made.
    §15.4 protects wrong prophecies, not absent ones.
    """
    from ..divergence.register import RegisterError, from_head_result, seal

    sidecar = dict(getattr(result, "sidecar", None) or {})
    if require_grounded and not (
        list(getattr(result, "cited_card_ids", None) or [])
        or sidecar.get("composer_sidecar")
    ):
        raise RegisterError(
            "refusing to seal: this run cited nothing and emitted no composer "
            "sidecar, so there is no claim in it to judge later (stop_reason="
            f"{getattr(result, 'stop_reason', '?')!r}). Re-run the head, or "
            "pass require_grounded=False if you really mean to register it."
        )
    horizon = horizon_year_for(result)
    entry = from_head_result(
        result,
        entry_id=entry_id
        or (
            f"prophecy:{sidecar.get('register', 'unknown')}:{horizon}:"
            f"{str(getattr(result, 'trace_id', '') or 'norun')[:8]}"
        ),
        review_date=review_date or f"{horizon}-01-01",
        kind="prophecy",
        shape=sidecar.get("shape") or "conditional",
        horizon_year=horizon,
        notes=(sidecar.get("publication") or {}).get("reason"),
    )
    return seal(
        entry,
        registry_path=registry_path,
        root=root,
        now=now,
        publish_threshold=(
            float(publish_threshold)
            if publish_threshold is not None
            else DEFAULT_PUBLISH_THRESHOLD
        ),
        allow_duplicate=allow_duplicate,
    )


__all__ = [
    "BRIEF_CHAR_RESERVE",
    "DEFAULT_CHAR_BUDGET",
    "DEFAULT_GRAMMAR",
    "DEFAULT_PUBLISH_THRESHOLD",
    "ERA_LABELS",
    "PROPHECY_REGISTERS",
    "REGISTERS",
    "ProphecyContextAssembler",
    "Register",
    "Vocabulary",
    "apply_vault_rule",
    "build_vocabulary",
    "build_window",
    "default_context_assembler",
    "era_at",
    "finalize",
    "horizon_year_for",
    "parse_sidecar_block",
    "precision_check",
    "prophecy_system_prompt",
    "register_for_year",
    "register_source",
    "resolve_register",
    "seal_prophecy",
    "select_brief",
    "verify_triggers",
    "vouch_signal",
    "watchlist_notice",
]
