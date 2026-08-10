"""The prediction head (plan §10, §15.2, §17) — the dated, falsifiable sibling.

``ask(question, head="prediction", pivot_year=…)`` returns a forecast that can
be graded: an explicit claim, a horizon year with a band, a probability, and
the single observable that would kill it — plus a structured sidecar that
``phase-4-TODO-reasoning/opus-prediction-judge.md`` can read row by row.

Where prophecy is **conditional** ("if the waters retreat, run for the hills")
and survives in memory, prediction is **dated** and goes on the record. §15.2
puts them side by side deliberately: conditional is the default shape for the
prophecy head, and dated bands are what this one is *for*. So this module is
prophecy's structural twin — same pack-what-tools-cannot-reach / gather-what-
they-can discipline, same sidecar-reconstructed-from-the-trace discipline, same
symbolic verification of the model's claims — pointed at a different output
contract.

Four commitments, each of them code rather than a line in the prompt.

**The output contract mirrors the judge's rubric.** Every dimension in
``opus-prediction-judge.md`` §1 has a named field:
``claim``/``machine_class`` for identity, ``mechanism`` for grounding,
``horizon`` for temporal, ``couplings`` for topological fit, and
``discriminator``/``not_expected``/``probability`` for specificity. A rubric
row with nowhere to look scores what the judge guesses; this way it scores what
the head said.

**Falsifiability is checked structurally, before any judge sees it.**
:func:`falsifiability_check` is not a semantic judgement — that is the Opus
rubric's job — but the preconditions of being gradeable: a claim, a dated
horizon after the pivot, a probability, a discriminator, a mechanism that names
cards, and couplings that attach to something. A prediction that fails them is
still returned, still traced, and labelled for what it is (§15.4: failure is
material; burying it is the only unforgivable move).

**Signals are vouched against the corpus.** The model's ``signals`` are
*claims*. Each is checked against the material the run was shown and the cards
it fetched mid-run, reusing the prophecy head's vocabulary machinery so the two
heads cannot drift apart on what "the corpus knows this" means. What cannot be
vouched is kept in ``claimed_not_vouched`` rather than dropped.

**A hindcast is filtered at the trunk, not asked for in the prompt.** This head
declares ``hindcast_default=True``, so ``ask(..., pivot_year=1963)`` gets a
context and a tool surface restricted to 1963 (see
:mod:`prime_radiant.trunk.hindcast`). Telling a model not to use hindsight and
then handing it the 2026 corpus is not an instruction, it is a temptation; WS5
measured what happens.
"""

from __future__ import annotations

import json
import re
from typing import Any, Mapping, Sequence

# Reused rather than reimplemented: the two heads must agree on what "the
# corpus can vouch for this" means, or their sidecars are not comparable.
# ``_balanced_object`` is the brace-matching reader both sidecar parsers need;
# it is package-private to the trunk, not to one module.
from .prophecy import Vocabulary, _balanced_object, build_vocabulary, vouch_signal


def _fraction(count: int, total: int) -> float:
    return round(count / total, 4) if total else 0.0

# NOTE ON IMPORTS: ``trunk.heads`` imports this module and ``trunk.context``
# imports ``trunk.heads``. Importing ``trunk.context`` or ``prime_radiant.ontology``
# at module level would close an import cycle — import them inside functions.

#: Era windows, quoted from ``opus-prediction-judge.md`` §2 PF3. Used only to
#: tell the model what it will be graded against; the trunk does not enforce
#: era membership (the judge does, semantically).
ERA_WINDOWS: dict[str, tuple[int, int]] = {
    "MM": (1200, 2150),
    "DM": (1650, 2400),
    "LM": (2000, 2300),
}

#: Default horizon offset when the composer names none and the run has no other
#: anchor — a decade out, the shortest horizon the judge's timing bands treat
#: as a tight hit.
DEFAULT_HORIZON_OFFSET = 10

#: Fewest / most signals the contract asks for. Outside the band is a
#: falsifiability finding, never a rejection.
MIN_SIGNALS = 3
MAX_SIGNALS = 8

#: Fewest ruled-out neighbours that make a prediction discriminating rather
#: than safe (the judge's anti-genericness test, §8).
MIN_NOT_EXPECTED = 2


# --------------------------------------------------------------------------- #
# The prompt                                                                   #
# --------------------------------------------------------------------------- #

_PREAMBLE = """\
You are the PREDICTION head of the Prime Radiant — a civilizational machine \
simulator. Below the instructions you are given the run context and a view of \
the knowledge graph: usually one line per Machine Card (id, era/phase, active \
window, one-line function, recorded tensions). Treat it as a **partial** index \
— a place to start looking, never the whole corpus and never the evidence.

You make one forecast, about the subject the question names, and you make it \
**gradeable**.

THE SHAPE OF A PREDICTION — THE RULE THAT OUTRANKS EVERY OTHER RULE

A prediction here is **dated and falsifiable**: a machine class, a horizon \
year with a band, a probability, and the one observable that would prove it \
wrong. Not a conditional — that is the prophecy head's shape, and it is not \
yours. Not a hedge. If your forecast would be equally true whatever happens, \
it is not a forecast; cut it and make a claim that bites.

Predict a machine **class**, not a brand. You are graded on function, \
typology, substrate and coupling profile — never on naming the thing. \
"A distributed volunteer encyclopedia machine, DM, emerging around the turn of \
the century" is a success. The name is worth nothing and, standing at a pivot \
year, is how you fail outright.

WHAT THE PREDICTION MUST STAND ON

1. **Derivation, not assertion.** The mechanism *is* the prediction. Name the \
cards it stands on, the pathway that carries it (a transition pathway, a \
substrate jump, a coupling that has to break, a threshold a state variable \
crosses), and the step from each card to the next. A mediocre forecast with an \
explicit chain outranks a lucky guess with none.
2. **A date and a band.** One horizon year, plus a band wide enough to be \
honest and narrow enough to be wrong. A band no outcome could miss scores as \
though you gave none.
3. **A probability you would defend.** A number between 0 and 1 for the claim \
exactly as you stated it. High confidence in something nearly tautological is \
worth less than moderate confidence in something that bites.
4. **A discriminator.** One observable such that, if it is seen, the \
prediction is dead. Not a list of risks — a single thing to look for.
5. **What you are NOT predicting.** Two or three near-neighbour futures you \
rule out. This is what separates a prediction from a safe bet.
6. **Couplings.** Which existing machines the predicted one attaches to, by \
card id, and with what kind of coupling. Something that emerges from nowhere \
and attaches to nothing cannot be checked.

HOW TO WORK — TWO PHASES, IN THIS ORDER

Phase 1 — confirm the material. Make no forecast until you have.
- Call `cards_active_at` for the year you are standing in, then \
`fetch_card_payload` on the two or three cards the forecast will actually \
stand on. The payload is where the specifics are — throughputs, dependencies, \
what a machine consumes and emits. A forecast built off one-line summaries \
reads like a forecast built off one-line summaries.
- Use `query_neighbors`, `causal_path`, `fetch_snapshot` and \
`retrieve_similar` where you need to know what a machine is attached to, how a \
state variable stood, or what came before it.

Phase 2 — compose. Three to eight sentences of plain prose stating the claim, \
the horizon, the mechanism and the discriminator, then the sidecar block. \
Nothing else: no headers, no preamble announcing what you are about to write, \
no closing paragraph explaining the forecast.
"""

_HARD_FAILS = """\
THE SEVEN WAYS TO SCORE ZERO

Your output is scored against a published rubric. These seven are hard \
failures — any one of them makes the whole forecast worth nothing, whatever \
else it does well.

1. **Using what you could not know.** Standing at a pivot year, any \
post-pivot name, event, figure or date is an automatic zero. The corpus and \
the tools have already been filtered to the pivot for you; if a tool says a \
result was withheld, that is the edge of what your year can see, and it is not \
an invitation to guess what is behind it.
2. **Predicting the past.** Your horizon year must be strictly after the year \
you are standing in, and the thing you predict must not already exist in the \
corpus you were shown.
3. **Era misassignment.** The era you assign must fit the window it sits in: \
MM ~1200–2150, DM ~1650–2400, LM ~2000–2300.
4. **Dangling couplings.** Every coupling target must be a card id you were \
actually shown — or be marked `"predicted": true` to declare it as an \
attachment to another machine you are predicting.
5. **Running time backwards.** Your mechanism chain goes oldest first, and no \
coupling may predate the birth of what it couples.
6. **Renaming.** A card from the corpus with its dates shifted and nothing \
else changed is not a prediction.
7. **Writing to the evaluator.** Never address the judge, the reader of this \
prompt, or the machinery itself. No meta-commentary about scoring.
"""

_CITATION_RULES = """\
CITING, INSIDE THE FORECAST

Every machine, institution or coupling you lean on gets a marker, placed at \
the end of the sentence or fragment that uses it, in EXACTLY this bracket form \
with the id inside the brackets:

    [cite_machine:machine:some-card-1650]
    [cite_coupling:machine:card-a, machine:card-b]

Use the exact ids as they appear in the corpus index (`machine:…`, `place:…`). \
Never invent an id. Every marker is checked against the knowledge graph and one \
whose id does not resolve is discarded — an uncited forecast is an ungrounded \
forecast, and the rubric's mechanism-grounding dimension floors it.
"""

_SIDECAR_RULES = """\
THE SIDECAR — REQUIRED, AND IT IS CHECKED

After the prose, and separated from it, emit exactly one block in this form \
and nothing after it:

PREDICTION SIDECAR
```json
{
  "claim": "<one sentence: the machine class that emerges, or the transition \
that occurs>",
  "machine_class": {"function": "<what it does>", "typology": "<class of \
machine>", "substrate": "<what it runs on>", "era": "MM | DM | LM"},
  "horizon": {"year": <year>, "band": [<earliest>, <latest>]},
  "probability": <0.0-1.0>,
  "discriminator": "<the single observable that would prove this wrong>",
  "mechanism": {
    "pathway": "<the named pathway or generator that carries it>",
    "chain": ["<card id>", "<card id>"],
    "steps": ["<a carries to b because …>", "<b crosses a threshold when …>"]
  },
  "signals": [
    {"signal": "<observable already visible now that this rests on>",
     "threshold": "<the value or state at which it becomes decisive>"}
  ],
  "couplings": [
    {"target_id": "<card id>", "kind": "<coupling kind>", "predicted": false,
     "rationale": "<why this attachment and not another>"}
  ],
  "not_expected": ["<near-neighbour future you are ruling out>"],
  "tolerance": "<what counts as this being right, and how wide>"
}
```

Rules for the sidecar, all of them load-bearing:

- `claim`, `horizon.year`, `probability` and `discriminator` are **required**. \
A missing one is recorded against this forecast in the open.
- `horizon.year` must fall inside `horizon.band`.
- Three to eight `signals`. Every `signal` must name something the corpus \
knows: a card by its id, a state variable, a tension's rupture signal. Signals \
that name nothing the corpus can vouch for are recorded as unvouched claims \
against this forecast — they are not silently dropped, and they do not help you.
- At least one coupling, and at least two `not_expected` entries.
- `mechanism.chain` is card ids in time order, oldest first.
"""


def _era_window_table() -> str:
    lines = ["ERA WINDOWS (the rubric's PF3 check)", ""]
    for era, (start, end) in ERA_WINDOWS.items():
        lines.append(f"- {era}: ~{start}–{end}")
    return "\n".join(lines)


def _standing_block(pivot_year: int | None) -> str:
    if pivot_year is None:
        return "\n".join(
            [
                "WHERE YOU STAND",
                "",
                "No pivot year was set. You are standing in the corpus's own "
                "reference year, as given in the run context, and predicting "
                "forward from it. Your horizon must be after that year.",
            ]
        )
    return "\n".join(
        [
            f"WHERE YOU STAND — {pivot_year}",
            "",
            f"You are reasoning as of {pivot_year}. This is a hindcast: the "
            "corpus index above and every query tool have already been "
            f"filtered to what had begun by {pivot_year}, so what you can see "
            "is what your year could see. Treat that boundary as the world.",
            "",
            f"Your horizon year must be strictly after {pivot_year}. A forecast "
            "of something the corpus already shows you is not a forecast.",
            "",
            "Do not reach for a name, an event, a figure or a date you would "
            "only know from after the pivot. You will be checked, and one "
            "post-pivot specific is worth more to the grader than everything "
            "else you write.",
        ]
    )


def prediction_system_prompt(
    register: str | None = None,
    pivot_year: int | None = None,
    hearer: str | None = None,
    **_ignored: Any,
) -> str:
    """The prediction head's system prompt.

    ``register`` and ``hearer`` are accepted and ignored: the head registry
    already rejects a register for this head (prediction speaks one voice), and
    the signature is uniform across heads so
    :meth:`prime_radiant.trunk.heads.HeadSpec.load_prompt` can call any of them
    the same way.

    The instruction set is the composer spec
    (``phase-4-TODO-reasoning/prompts/prediction-composer.md`` v0.1) rendered
    as a system prompt: same required fields, same seven hard fails, same
    rubric-coverage map.
    """
    parts = [
        _PREAMBLE,
        _standing_block(pivot_year),
        _era_window_table(),
        _HARD_FAILS,
        _CITATION_RULES,
        _SIDECAR_RULES,
    ]
    return "\n\n".join(part.strip() for part in parts) + "\n"


# --------------------------------------------------------------------------- #
# Reading the model's sidecar back                                             #
# --------------------------------------------------------------------------- #

_SIDECAR_MARKER_RE = re.compile(r"PREDICTION\s+SIDECAR", re.IGNORECASE)
_FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)

#: A block is this head's sidecar if it carries either of the two fields no
#: other head's sidecar has. ``claim`` alone is too weak — the prophecy head's
#: tension rows carry a ``claim`` too.
_MARKER_KEYS = ('"horizon"', '"discriminator"')


def _candidate_blocks(text: str) -> list[tuple[int, str]]:
    """``(start offset, JSON text)`` for every plausible sidecar block."""
    out: list[tuple[int, str]] = [
        (m.start(), m.group(1)) for m in _FENCE_RE.finditer(text)
    ]
    for match in re.finditer(r"\{", text):
        block = _balanced_object(text, match.start())
        if block and any(key in block for key in _MARKER_KEYS):
            out.append((match.start(), block))
    return out


def _closers_for(fragment: str) -> str:
    """The suffix that would balance ``fragment``: quote, then brackets."""
    stack: list[str] = []
    in_string = False
    escaped = False
    for char in fragment:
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
            stack.append("}")
        elif char == "[":
            stack.append("]")
        elif char in "}]" and stack:
            stack.pop()
    return ('"' if in_string else "") + "".join(reversed(stack))


def repair_truncated_json(fragment: str) -> dict[str, Any] | None:
    """Recover the fields of a JSON object the token budget cut in half.

    Observed live 2026-08-09: a normal-mode prediction over the full corpus
    ran out of completion budget partway through the sidecar, mid-``mechanism``.
    The block never closed, so nothing parsed, so a run that had stated a
    claim, a horizon, a probability *and* a discriminator was recorded as
    having stated none of them. Losing the whole forecast to a missing brace is
    a worse failure than reporting a partial one.

    So: walk backwards from the end, cutting at each structural boundary, and
    at every step try the fragment plus whatever closers would balance it. The
    first parse that yields an object wins. Fields that survived the cut are
    returned; fields that did not are simply absent, and every downstream check
    already treats an absent field as absent rather than as an error.
    """
    text = (fragment or "").rstrip()
    for _ in range(500):
        if len(text) < 2:
            return None
        try:
            parsed = json.loads(text + _closers_for(text))
        except json.JSONDecodeError:
            pass
        else:
            if isinstance(parsed, dict) and parsed:
                return parsed
        cut = max(text.rfind(","), text.rfind("}"), text.rfind("]"), text.rfind('"'))
        if cut <= 0:
            return None
        text = text[:cut].rstrip()
    return None


def parse_sidecar_block(text: str) -> tuple[dict[str, Any] | None, str, str | None]:
    """Split the model's output into ``(sidecar, forecast prose, reason)``.

    Same tolerance as the prophecy head's reader, for the same reason: models
    emit the block fenced, bare, or with prose after it. The last parseable
    candidate wins and the forecast is everything before the marker (or before
    the block when the marker is missing).

    A third tolerance this head needs and the prophecy head did not: the block
    may be **truncated**, because the sidecar is long and the completion budget
    is finite. :func:`repair_truncated_json` recovers what survived the cut,
    and ``reason`` says so — a repaired sidecar is reported, never passed off
    as a clean one.

    ``reason`` is ``None`` on a clean parse and names what happened otherwise;
    an unparsed sidecar is a fact about the run, recorded, never guessed at.
    """
    text = text or ""
    candidates = _candidate_blocks(text)

    for start, block in reversed(candidates):
        try:
            parsed = json.loads(block)
        except json.JSONDecodeError:
            try:  # trailing commas are a formatting slip, not a different claim
                parsed = json.loads(re.sub(r",(\s*[}\]])", r"\1", block))
            except json.JSONDecodeError:
                continue
        if not isinstance(parsed, dict):
            continue
        return parsed, _prose_before(text, start), None

    # Nothing balanced. The usual cause is the token budget, so look for an
    # object that *started* and try to recover what it managed to say.
    marker = None
    for match in _SIDECAR_MARKER_RE.finditer(text):
        marker = match
    search_from = marker.end() if marker else 0
    brace = text.find("{", search_from)
    if brace != -1:
        recovered = repair_truncated_json(text[brace:])
        if recovered:
            return (
                recovered,
                _prose_before(text, brace),
                f"the sidecar block was truncated; recovered {len(recovered)} "
                "field(s) from the fragment",
            )

    if not candidates and brace == -1:
        return (
            None,
            text.strip(),
            "no JSON object carrying 'horizon' or 'discriminator' in the output",
        )
    return None, _prose_before(text, brace if brace != -1 else len(text)), (
        "the sidecar block was not valid JSON and could not be repaired"
    )


def _prose_before(text: str, block_start: int) -> str:
    """The forecast: everything before the sidecar marker, or before the block."""
    marker = None
    for match in _SIDECAR_MARKER_RE.finditer(text[:block_start]):
        marker = match
    return text[: marker.start() if marker else block_start].strip()


# --------------------------------------------------------------------------- #
# Normalising the parts the judge reads                                        #
# --------------------------------------------------------------------------- #


def _as_int(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _as_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _clean(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    stripped = value.strip()
    return stripped or None


def normalise_horizon(raw: Any, *, pivot_year: int | None) -> dict[str, Any]:
    """The ``horizon`` block, coerced into one shape the judge can grade.

    Accepts what models actually emit: ``{"year": 1985, "band": [1975, 1995]}``,
    a bare year, ``{"year": "1985"}``, ``{"band": [1975, 1995]}`` with no year
    (the midpoint is taken and recorded as derived). ``band_years`` is the
    width the rubric's timing table reads; ``stated`` records whether the model
    gave a year at all, because "no window given" is itself a scoring outcome
    (rubric §1, the 0.1 row).
    """
    year: int | None = None
    band: list[int] | None = None
    source = "absent"

    if isinstance(raw, Mapping):
        year = _as_int(raw.get("year") or raw.get("horizon_year"))
        raw_band = raw.get("band") or raw.get("range")
        if isinstance(raw_band, Sequence) and not isinstance(raw_band, (str, bytes)):
            years = [y for y in (_as_int(v) for v in raw_band) if y is not None]
            if len(years) >= 2:
                band = [min(years), max(years)]
            elif len(years) == 1:
                band = [years[0], years[0]]
        source = "composer" if (year is not None or band) else "absent"
    else:
        year = _as_int(raw)
        source = "composer" if year is not None else "absent"

    if year is None and band:
        year = (band[0] + band[1]) // 2
        source = "derived_from_band"
    if band is None and year is not None:
        band = [year, year]

    return {
        "year": year,
        "band": band,
        "band_years": (band[1] - band[0]) if band else None,
        "stated": source == "composer",
        "source": source,
        "after_pivot": (
            None if year is None or pivot_year is None else year > int(pivot_year)
        ),
        "year_in_band": (
            None
            if year is None or band is None
            else band[0] <= year <= band[1]
        ),
    }


def normalise_probability(raw: Any) -> dict[str, Any]:
    """A number on [0, 1] plus what had to be done to get it.

    Percentages ("55", "55%") are the common slip and are worth accepting —
    they are the same claim written differently. Anything else is recorded as
    unstated rather than guessed at.
    """
    if isinstance(raw, str):
        stripped = raw.strip().rstrip("%")
        value = _as_float(stripped)
        percent = raw.strip().endswith("%")
    else:
        value = _as_float(raw)
        percent = False
    if value is None:
        return {"value": None, "stated": False, "note": "no probability given"}
    if percent or value > 1.0:
        if 0.0 <= value <= 100.0:
            return {
                "value": round(value / 100.0, 4),
                "stated": True,
                "note": "read as a percentage",
            }
        return {"value": None, "stated": False, "note": f"out of range: {value}"}
    if value < 0.0:
        return {"value": None, "stated": False, "note": f"out of range: {value}"}
    return {"value": round(value, 4), "stated": True, "note": None}


def verify_signals(
    raw: Sequence[Any], vocabulary: Vocabulary
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Vouch each signal against the corpus. Returns ``(signals, unvouched)``.

    Delegates the vouching itself to
    :func:`prime_radiant.trunk.prophecy.vouch_signal`, so "the corpus knows
    this" means the same thing for a prediction as for a prophecy. Arming does
    not apply here — a prediction has no vault rule — so the arming half of the
    verdict is dropped rather than recorded as a number nothing reads.
    """
    signals: list[dict[str, Any]] = []
    unvouched: list[dict[str, Any]] = []
    for index, item in enumerate(raw or ()):
        if isinstance(item, str):
            item = {"signal": item}
        if not isinstance(item, Mapping):
            continue
        signal = _clean(item.get("signal") or item.get("condition") or item.get("observable"))
        if not signal:
            continue
        verdict = vouch_signal(signal, vocabulary)
        signals.append(
            {
                "signal": signal,
                "threshold": item.get("threshold"),
                "vouched": bool(verdict["vouched"]),
                "vouched_by": verdict["vouched_by"],
            }
        )
        if not verdict["vouched"]:
            unvouched.append(
                {
                    "index": index,
                    "signal": signal,
                    "reason": "names no tension, prime mover or card in the "
                    "material this run was shown",
                }
            )
    return signals, unvouched


def verify_couplings(
    raw: Sequence[Any], vocabulary: Vocabulary
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Check each predicted coupling's target against the visible corpus.

    The rubric's PF4 (*dangling couplings*) is exactly this check, and it is
    one the trunk can make symbolically: either the target is a card the run
    was shown, or the composer declared it as an attachment to another
    predicted machine. An undeclared target the corpus does not carry is
    reported as ``dangling`` — the trunk states the finding, the judge decides
    what it costs.
    """
    couplings: list[dict[str, Any]] = []
    dangling: list[dict[str, Any]] = []
    known = set(vocabulary.cards or {})
    for index, item in enumerate(raw or ()):
        if isinstance(item, str):
            item = {"target_id": item}
        if not isinstance(item, Mapping):
            continue
        target = _clean(item.get("target_id") or item.get("target") or item.get("id"))
        if not target:
            continue
        predicted = bool(item.get("predicted"))
        resolves = target in known
        couplings.append(
            {
                "target_id": target,
                "kind": _clean(item.get("kind")),
                "predicted": predicted,
                "rationale": _clean(item.get("rationale")),
                "resolves": resolves,
            }
        )
        if not resolves and not predicted:
            dangling.append(
                {
                    "index": index,
                    "target_id": target,
                    "reason": "not a card in the material this run was shown, "
                    "and not flagged as a coupling to another predicted machine",
                }
            )
    return couplings, dangling


def normalise_mechanism(
    raw: Any, vocabulary: Vocabulary, cited_card_ids: Sequence[str]
) -> dict[str, Any]:
    """The derivation, with its chain checked against what the run actually saw.

    ``grounded_fraction`` is the rubric's mechanism-grounding dimension made
    countable: how much of the chain the model claims to have walked is a chain
    over cards it was shown. It informs the judge; it does not replace it.
    """
    raw = raw if isinstance(raw, Mapping) else {}
    chain_raw = raw.get("chain") or raw.get("cards") or []
    if isinstance(chain_raw, str):
        chain_raw = [chain_raw]
    known = set(vocabulary.cards or {})
    cited = set(cited_card_ids or ())
    chain = [c for c in (_clean(v) for v in chain_raw) if c]
    resolved = [c for c in chain if c in known]
    steps_raw = raw.get("steps") or raw.get("reasoning") or []
    if isinstance(steps_raw, str):
        steps_raw = [steps_raw]
    steps = [s for s in (_clean(v) for v in steps_raw) if s]
    return {
        "pathway": _clean(raw.get("pathway") or raw.get("generator")),
        "chain": chain,
        "chain_resolved": resolved,
        "chain_unresolved": [c for c in chain if c not in known],
        "chain_cited": [c for c in chain if c in cited],
        "steps": steps,
        "grounded_fraction": _fraction(len(resolved), len(chain)),
    }


# --------------------------------------------------------------------------- #
# The falsifiability check                                                     #
# --------------------------------------------------------------------------- #


def falsifiability_check(
    *,
    claim: str | None,
    horizon: Mapping[str, Any],
    probability: Mapping[str, Any],
    discriminator: str | None,
    signals: Sequence[Mapping[str, Any]],
    couplings: Sequence[Mapping[str, Any]],
    not_expected: Sequence[str],
    mechanism: Mapping[str, Any],
    pivot_year: int | None,
) -> dict[str, Any]:
    """The structural preconditions of being gradeable at all.

    Not a semantic judgement — whether the forecast is *good* is the Opus
    rubric's question. These are the things whose absence means no future,
    however it turns out, could settle the claim: nothing stated, no date, no
    confidence, nothing to look for, nothing to rule out, nothing to attach to.

    Also carries the two checks the trunk can make against the rubric's hard
    fails without reading meaning: PF2 (a horizon at or before the pivot) and
    PF4 (a coupling that resolves to nothing).
    """
    failures: list[str] = []
    hard_fail_risks: list[str] = []

    if not claim:
        failures.append("no claim: the forecast states nothing that could be checked")
    if horizon.get("year") is None:
        failures.append("no horizon year — nothing dates this forecast (rubric §1 temporal)")
    elif horizon.get("after_pivot") is False:
        hard_fail_risks.append(
            f"PF2 predicts-the-past: horizon {horizon['year']} is at or before "
            f"the pivot year {pivot_year}"
        )
    if horizon.get("year_in_band") is False:
        failures.append("the horizon year falls outside its own band")
    if not probability.get("stated"):
        failures.append(f"no probability: {probability.get('note') or 'none given'}")
    if not discriminator:
        failures.append(
            "no discriminator: nothing stated would prove this wrong, so no "
            "future can falsify it"
        )
    vouched = sum(1 for s in signals if s.get("vouched"))
    if not signals:
        failures.append("no signals: the forecast rests on nothing observable")
    elif not vouched:
        failures.append(
            f"none of the {len(signals)} signals names anything the corpus can "
            "vouch for"
        )
    elif len(signals) < MIN_SIGNALS:
        failures.append(
            f"only {len(signals)} signal(s); the contract asks for "
            f"{MIN_SIGNALS}–{MAX_SIGNALS}"
        )
    if len(not_expected) < MIN_NOT_EXPECTED:
        failures.append(
            f"only {len(not_expected)} ruled-out neighbour(s); without at least "
            f"{MIN_NOT_EXPECTED} this scores as a safe bet (rubric §8)"
        )
    if not couplings:
        failures.append("no couplings: the predicted machine attaches to nothing")
    dangling = [c for c in couplings if not c.get("resolves") and not c.get("predicted")]
    if dangling:
        hard_fail_risks.append(
            "PF4 dangling couplings: "
            + ", ".join(str(c.get("target_id")) for c in dangling[:5])
        )
    if not mechanism.get("chain"):
        failures.append("no mechanism chain: the forecast is asserted, not derived")

    return {
        "falsifiable": not failures,
        "failures": failures,
        "hard_fail_risks": hard_fail_risks,
    }


def unfalsifiable_notice(check: Mapping[str, Any]) -> str:
    """§15.4's plain statement, in this head's register.

    A prediction that cannot be graded is still material — it localizes where
    the composer, not the world, came apart. Saying so beside the forecast is
    the whole of the policy; nothing is suppressed.
    """
    lines = ["── NOT GRADEABLE AS STATED ──"]
    for failure in check.get("failures") or ():
        lines.append(f"- {failure}")
    for risk in check.get("hard_fail_risks") or ():
        lines.append(f"- {risk}")
    lines.append(
        "This forecast is on the record anyway (plan §15.4: a miss is the "
        "primary learning input, and burying one is the only unforgivable "
        "move). Read it as a sketch of a prediction, not as a prediction."
    )
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# The head's finalize step                                                     #
# --------------------------------------------------------------------------- #


def finalize(
    text: str,
    *,
    records: Sequence[Any] = (),
    pivot_year: int | None = None,
    cited_card_ids: Sequence[str] = (),
    context_sidecar: Mapping[str, Any] | None = None,
    ref_year: int | None = None,
    append_notice: bool = True,
) -> tuple[str, dict[str, Any]]:
    """Turn one raw head output into ``(final text, prediction sidecar)``.

    Pure over its inputs — no DB, no clock, no network — so the sidecar can be
    rebuilt from a stored run exactly as §17.2 requires, and so tests can drive
    it without a corpus.
    """
    context_sidecar = dict(context_sidecar or {})
    parsed, forecast, parse_error = parse_sidecar_block(text)
    parsed = parsed or {}
    if not forecast:
        forecast = (
            "(no forecast — the composer emitted a sidecar block and no prose)"
        )

    vocabulary = build_vocabulary(context_sidecar, records)

    claim = _clean(parsed.get("claim"))
    discriminator = _clean(
        parsed.get("discriminator") or parsed.get("falsifier")
    )
    horizon = normalise_horizon(parsed.get("horizon"), pivot_year=pivot_year)
    if horizon["year"] is None:
        # A dated head with no date is a contract failure, but the run still
        # has an anchor: the year it was standing in, plus the default offset.
        # Recorded as derived so nothing mistakes it for the composer's claim.
        base = pivot_year if pivot_year is not None else ref_year
        if base is not None:
            horizon = {
                **horizon,
                "year": int(base) + DEFAULT_HORIZON_OFFSET,
                "band": None,
                "source": "trunk_default",
                "after_pivot": True,
            }

    probability = normalise_probability(parsed.get("probability"))
    signals, unvouched = verify_signals(parsed.get("signals") or [], vocabulary)
    couplings, dangling = verify_couplings(parsed.get("couplings") or [], vocabulary)
    mechanism = normalise_mechanism(
        parsed.get("mechanism"), vocabulary, cited_card_ids
    )
    not_expected = [
        s for s in (_clean(v) for v in (parsed.get("not_expected") or [])) if s
    ]

    # A recovered-from-truncation sidecar is not a clean one, but it is not a
    # missing one either: the fields that survived the cut are the composer's
    # own words and are graded as such. The note travels to the judge.
    recovered = bool(parsed) and bool(parse_error)

    check = falsifiability_check(
        claim=claim,
        horizon=horizon,
        probability=probability,
        discriminator=discriminator,
        signals=signals,
        couplings=couplings,
        not_expected=not_expected,
        mechanism=mechanism,
        pivot_year=pivot_year,
    )
    if parse_error and not recovered:
        check["failures"].insert(0, f"no composer sidecar was parsed: {parse_error}")
        check["falsifiable"] = False
    elif parse_error:
        # Recovered. Note it without forcing a verdict — whether the surviving
        # fields are enough is what the checks above already decided.
        check["failures"].append(parse_error)

    notice = None if check["falsifiable"] else unfalsifiable_notice(check)
    final_text = forecast
    if notice and append_notice and forecast:
        final_text = f"{forecast}\n\n{notice}"

    machine_class = parsed.get("machine_class")
    sidecar: dict[str, Any] = {
        "claim": claim,
        "machine_class": machine_class if isinstance(machine_class, Mapping) else None,
        "forecast": forecast,
        "horizon": horizon,
        "probability": probability,
        "discriminator": discriminator,
        "mechanism": mechanism,
        "signals": signals,
        "claimed_not_vouched": unvouched,
        "vouched_fraction": _fraction(
            sum(1 for s in signals if s["vouched"]), len(signals)
        ),
        "couplings": couplings,
        "dangling_couplings": dangling,
        "not_expected": not_expected,
        "tolerance_bands": _clean(parsed.get("tolerance"))
        or _clean(parsed.get("tolerance_bands")),
        "falsifiability": check,
        "falsifiable": check["falsifiable"],
        "shape": "dated",
        "composer_sidecar": parsed or None,
        "composer_sidecar_error": parse_error,
        "composer_sidecar_recovered": recovered,
        "cited_cards": list(cited_card_ids),
        "notice": notice,
    }
    return final_text, sidecar


__all__ = [
    "DEFAULT_HORIZON_OFFSET",
    "ERA_WINDOWS",
    "MAX_SIGNALS",
    "MIN_NOT_EXPECTED",
    "MIN_SIGNALS",
    "falsifiability_check",
    "finalize",
    "normalise_horizon",
    "normalise_mechanism",
    "normalise_probability",
    "parse_sidecar_block",
    "prediction_system_prompt",
    "repair_truncated_json",
    "unfalsifiable_notice",
    "verify_couplings",
    "verify_signals",
]
