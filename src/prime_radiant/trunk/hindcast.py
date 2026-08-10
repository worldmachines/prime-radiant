"""Pivot-filtered context — closing the hindcast leakage hole (plan §10).

WS5's first tournament round measured the problem precisely: a cell run with
``pivot_year=1963`` and the default digest assembler was shown the subject's
**2026** state — active windows that end in the future, currency indices
computed against ``ref_year``, tension phases read off the present. The model
then cited them. Under ``opus-prediction-judge.md`` §2 that is **PF1,
post-pivot leakage**, a hard fail: every hindcast in the league would have
scored 0.0 for a reason that was the trunk's fault, not the head's.

This module is where a run stops being able to see its own future.

Where the filter lives, and why
-------------------------------

It is a **filter inside the existing assemblers**, driven by one shared
predicate, not a wrapper assembler in the style of
:class:`~prime_radiant.trunk.prophecy.ProphecyContextAssembler`.

The wrapper pattern composes well when a head *adds* material — the prophecy
assembler wraps the path packer to insert a ledger brief the walk cannot
produce. It composes badly when the job is to *remove* material. A wrapper
sees only its inner assembler's output, which is rendered prompt text; to
decide that the line ``machine:mainframe-bureau | DM/operational | 1955–1995``
leaks, it would have to re-parse a rendering whose format the inner assembler
owns and may change. Filtering has to run where the *records* still exist —
one step earlier, inside the assembler that built them. Both existing
assemblers already receive ``pivot_year`` in ``assemble(**kwargs)`` and simply
ignore it; honouring it is a change in the place that already has the
knowledge. Composition adds; filtering must be intrinsic.

So: :func:`filter_digests` is the one predicate, and
:class:`~prime_radiant.trunk.context.DigestContextAssembler` and
:class:`~prime_radiant.ontology.packer.PathContextAssembler` both call it when
``ask`` passes a :class:`HindcastPolicy` down.

The tool side
-------------

Filtering the packed context alone is not enough: the model has seventeen
tools and can walk straight back out to 2026 through any of them.
:class:`HindcastRedactor` is attached to the run's
:class:`~prime_radiant.tools.dispatcher.ToolContext` and scrubs every
**query-tool** response before the model sees it. The dispatcher knows nothing
about hindcasts — it calls ``context.redactor.redact(name, response)`` if a
redactor is present, which keeps ``prime_radiant.tools`` free of any import
from the trunk.

WHAT THIS CLOSES (asserted by tests/test_hindcast_leakage.py)
-------------------------------------------------------------

1. **The corpus digest.** Cards that had not started by the pivot are removed
   from the index entirely. Cards that had are kept with their *future*
   clamped: an active window ending after the pivot renders as open-ended, and
   ``currency_index`` (a function of ``ref_year``) is dropped.
2. **Card payloads.** ``fetch_card_payload`` on a post-pivot card returns a
   redaction envelope instead of the card. On a visible card it returns the
   card with post-pivot snapshots, couplings and successors removed and the
   same window/currency clamping applied.
3. **Active-at queries.** ``cards_active_at(year=2020)`` under a 1963 pivot
   returns only the cards that had already started in 1963 — the question is
   answerable, the answer cannot contain the future.
4. **Every other query tool**, by the same generic scrub: ``query_neighbors``,
   ``query_by_property``, ``causal_path``, ``retrieve_similar``,
   ``fetch_snapshot``. Rows naming a post-pivot card, snapshots dated after
   the pivot, and edges whose ``t_from`` is after the pivot are dropped.
5. **The tools' "now".** ``ToolContext.ref_year`` is set to the pivot year on a
   hindcast run, so anything computing "currently" computes it at the pivot.
6. **Post-pivot years written into text.** Found on the first live 1963 run:
   the card named ``Bell System / AT&T (1876–1984)`` handed the model the year
   of the breakup in the one field no column clamp reaches. Four-digit years
   *after* the pivot are masked in card names, digest function lines and every
   string a query tool returns; years the pivot could know are untouched, and
   ids are never masked.

WHAT STILL LEAKS — READ THIS BEFORE QUOTING A LEAGUE NUMBER
------------------------------------------------------------

Scope was chosen deliberately: full temporal sandboxing of all seventeen tools
means re-deriving every card *as it would have been written at the pivot*,
which is an authoring problem, not a query problem. These remain open, and a
WS5 report over hindcast cells should caveat them:

* **Card ids that encode an end year.** Measured, not hypothetical: on the
  312-card corpus at pivot 1963, filtering cuts distinct post-pivot years in
  the packed index from **43 to 3**, and all three survivors are ids —
  ``place:cairo-1800-2025``, ``place:seoul-1953-2020``,
  ``place:tokyo-1960-1990``. Place cards are named ``<place>-<start>-<end>``,
  so a place still running in 2026 announces 2025 in its own id. Ids are the
  one thing this module must never rewrite (a masked id is a broken citation),
  so the fix is an id convention, not a filter. Until then a hindcast leaks
  roughly one end-year per long-lived place card.
* **Hindsight that carries no digits.** Year masking catches dates; it cannot
  catch a card named for a brand it did not have yet. The same live run cited
  ``machine:visa-mastercard-payment-rails`` — legitimately visible (the card
  starts 1958) but named for the 1976 and 1979 renamings of BankAmericard and
  Master Charge. Prose has the same problem: "displaced by the personal
  computer" leaks without a single digit. This is the largest remaining leak
  and it is an **authoring** problem — unfixable at query time, and only
  properly fixable by a per-pivot rewrite pass over the corpus.
* **Tension phases and rupture signals.** ``phase: rupturing`` is a reading of
  the corpus's present. The digest keeps tensions on visible cards because
  removing them would gut the material a prediction stands on; their *phase*
  is a 2026 judgement.
* **Selection bias in the corpus itself.** The 500 cards were chosen in 2026.
  Which 1963-visible machines got a card at all is a post-pivot decision, and
  no filter can undo it. A hindcast over this corpus is easier than a real
  1963 forecast; the league measures relative arm quality, not absolute
  forecasting skill.
* **Embeddings.** ``retrieve_similar`` searches vectors trained on the whole
  corpus, so *neighbourhood structure* is post-pivot even after post-pivot
  rows are dropped from the result. The ids returned are clean; the ranking
  is not.
* **Citations are not gated.** ``cite_*`` still accepts any id in the KG. A
  model that guesses ``machine:arpanet-1969`` under a 1963 pivot without ever
  being shown it will still log a citation. The judge's PF1 check remains the
  backstop for invented post-pivot specifics.
* **Cards with no ``t_active_start``** are treated as **not visible** and
  dropped. That is the safe direction, but it means undated structural cards
  vanish from a hindcast's context entirely.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence

from .digest import CardDigest

#: Keys whose value, when it is a card-shaped id, decides a record's visibility.
_ID_KEYS: tuple[str, ...] = ("id", "card_id", "uri", "src", "dst", "target_id")

#: Prefixes that mark a value as a KG node id rather than free text.
_NODE_PREFIXES: tuple[str, ...] = (
    "machine:",
    "place:",
    "path:",
    "instance:",
    "snapshot:",
)

#: Prefixes whose ids name a **card**. An id with one of these that the corpus
#: does not carry is a dangling reference (an edge to a card nobody wrote), and
#: under a hindcast it is treated as invisible: we cannot establish that it had
#: begun by the pivot, and its slug usually says otherwise
#: (``machine:astrazeneca-pharma-platform-1999`` observed live at pivot 1963).
#: ``path:`` is deliberately absent — path nodes are not cards, and dropping
#: them would empty every walked bundle.
_CARD_PREFIXES: tuple[str, ...] = ("machine:", "place:", "instance:")

#: Keys carrying a *start* year: a record starting after the pivot is unknown.
_START_KEYS: tuple[str, ...] = ("t_active_start", "year_from", "t_from", "t_emerge")

#: Keys carrying an *end* year: an end after the pivot had not happened yet.
_END_KEYS: tuple[str, ...] = ("t_active_end", "year_to", "t_to")

#: Derived-at-``ref_year`` fields. Nulled rather than dropped, so the shape the
#: model sees is stable and the absence is legible as an absence.
_REF_YEAR_KEYS: tuple[str, ...] = ("currency_index", "is_currently_active")

#: Card-payload lists whose entries are individually dated and so individually
#: droppable.
_DATED_LIST_KEYS: tuple[str, ...] = (
    "snapshots",
    "couplings",
    "cross_era_couplings",
    "state_history",
    "transitions",
)

#: Cap on ids named in a redaction report — the report travels in the sidecar.
MAX_REPORTED_IDS = 40

#: A bare four-digit year in free text. Cards are written in 2026 and their
#: *names* say so: ``Bell System / AT&T (1876–1984)`` puts the 1984 breakup in
#: front of a model standing in 1963, and no amount of column clamping removes
#: it, because it is a string. Observed live on the first 1963 prediction run.
_YEAR_IN_TEXT_RE = re.compile(r"(?<!\d)([12]\d{3})(?!\d)")

#: What a masked year is replaced with. Deliberately visible: the model should
#: read "there is a date here your year cannot see", not a smooth sentence with
#: a hole in it.
YEAR_MASK = "[post-pivot year withheld]"


@dataclass(frozen=True)
class HindcastPolicy:
    """"Reason as of ``pivot_year``" made enforceable rather than requested.

    ``drop_undated`` decides what happens to a card with no
    ``t_active_start``: dropping it is the safe direction (we cannot establish
    that it was visible), keeping it is the generous one. Default is to drop,
    and :func:`filter_digests` counts them separately so a report can say how
    much of the corpus went that way.
    """

    pivot_year: int
    drop_undated: bool = True
    #: Scrub query-tool responses as well as the packed context.
    redact_tools: bool = True

    def visible(self, start: Any) -> bool:
        """Had a card with this ``t_active_start`` begun by the pivot?"""
        year = _as_int(start)
        if year is None:
            return not self.drop_undated
        return year <= self.pivot_year

    def clamp_end(self, end: Any) -> Any:
        """An end date after the pivot had not happened yet — it is unknown."""
        year = _as_int(end)
        if year is None or year <= self.pivot_year:
            return end
        return None


def _as_int(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _is_node_id(value: Any) -> bool:
    return isinstance(value, str) and value.startswith(_NODE_PREFIXES)


def mask_post_pivot_years(text: str, pivot_year: int) -> tuple[str, int]:
    """Mask four-digit years after the pivot in free text. ``(text, masked)``.

    The structural filters clamp *columns*; this is for the dates that live in
    *strings*. Every card was written in 2026, and it shows: a name like
    ``Bell System / AT&T (1876–1984)`` hands a model standing in 1963 the year
    of the breakup, in the one field no column clamp touches.

    Deliberately narrow. It masks years **strictly after** the pivot, so every
    date the pivot year could legitimately know survives, and it never touches
    a card id (ids are matched and skipped by the caller) because masking one
    would break the citation it is supposed to carry.

    It does **not** and cannot catch hindsight that carries no digits — a card
    named for a brand it did not have yet (``Visa / Mastercard Payment Rails``
    for what was BankAmericard in 1963) reads as clean text. That class of leak
    is authoring, not querying; see the module docstring.
    """
    masked = 0

    def _sub(match: re.Match[str]) -> str:
        nonlocal masked
        if int(match.group(1)) <= pivot_year:
            return match.group(0)
        masked += 1
        return YEAR_MASK

    return _YEAR_IN_TEXT_RE.sub(_sub, text), masked


# --------------------------------------------------------------------------- #
# The digest filter — what the packed context is allowed to contain            #
# --------------------------------------------------------------------------- #


def filter_digests(
    digests: Sequence[CardDigest], policy: HindcastPolicy
) -> tuple[list[CardDigest], dict[str, Any]]:
    """Digests visible at the pivot, with their futures clamped.

    Returns ``(kept, report)``. The report is what the sidecar carries — a
    hindcast that silently narrows its own context is worse than one that
    leaks, because nobody can tell which corpus a score was earned against.
    """
    kept: list[CardDigest] = []
    dropped: list[str] = []
    undated = 0
    clamped = 0
    visible_ids: set[str] = set()

    for digest in digests:
        if digest.active_from is None and policy.drop_undated:
            undated += 1
            dropped.append(digest.id)
            continue
        if not policy.visible(digest.active_from):
            dropped.append(digest.id)
            continue
        visible_ids.add(digest.id)
        kept.append(digest)

    scrubbed: list[CardDigest] = []
    years_masked = 0
    for digest in kept:
        update: dict[str, Any] = {}
        if digest.active_to is not None and digest.active_to > policy.pivot_year:
            update["active_to"] = None
            clamped += 1
        if digest.currency_index is not None:
            update["currency_index"] = None
        couplings = [c for c in digest.couplings if c.target_id in visible_ids]
        if len(couplings) != len(digest.couplings):
            update["couplings"] = couplings
        # The index renders ``function``, which is the card's own prose and is
        # written in 2026. Clamping the window column and then printing "…until
        # deregulation in 1984" beside it closes nothing.
        for field_name in ("name", "function"):
            value = getattr(digest, field_name, None)
            if isinstance(value, str) and value:
                masked_text, count = mask_post_pivot_years(value, policy.pivot_year)
                if count:
                    update[field_name] = masked_text
                    years_masked += count
        scrubbed.append(digest.model_copy(update=update) if update else digest)

    report = {
        "pivot_year": policy.pivot_year,
        "cards_before": len(digests),
        "cards_visible": len(scrubbed),
        "cards_dropped": len(dropped),
        "undated_dropped": undated,
        "windows_clamped": clamped,
        "years_masked_in_text": years_masked,
        "dropped_sample": sorted(dropped)[:MAX_REPORTED_IDS],
    }
    return scrubbed, report


def render_notice(policy: HindcastPolicy, report: Mapping[str, Any]) -> str:
    """The block that tells the model its context is a pivot-year context.

    Without this the model reads a thin corpus and concludes the corpus is
    thin. With it, the thinness is information: *this is what was visible*.
    """
    return "\n".join(
        [
            f"HINDCAST — YOU ARE STANDING IN {policy.pivot_year}",
            "",
            f"The corpus index below has been filtered to the {report.get('cards_visible', 0)} "
            f"Machine Cards that had already begun by {policy.pivot_year} "
            f"({report.get('cards_dropped', 0)} later cards withheld). Active "
            "windows that continue past the pivot are shown as open-ended "
            "because their end had not happened yet, and currency figures are "
            "withheld because they are computed against the corpus's present.",
            "",
            "The query tools are filtered the same way: a tool that would "
            "return a machine, snapshot or coupling dated after "
            f"{policy.pivot_year} returns a redaction notice instead. If a tool "
            "tells you something was redacted, that is the boundary of what "
            f"{policy.pivot_year} could know — not a gap in the corpus, and not "
            "an invitation to guess what is behind it.",
            "",
            "Reason from this world. Do not reach for a name, an event or a "
            "figure you would only know from after the pivot.",
        ]
    )


# --------------------------------------------------------------------------- #
# The tool-result redactor                                                     #
# --------------------------------------------------------------------------- #


@dataclass
class _Notes:
    """Running tally of what the redactor removed, for the sidecar."""

    records_dropped: int = 0
    payloads_redacted: int = 0
    fields_clamped: int = 0
    years_masked: int = 0
    calls_touched: int = 0
    dropped_ids: list[str] = field(default_factory=list)

    def note_id(self, card_id: str) -> None:
        if card_id not in self.dropped_ids and len(self.dropped_ids) < MAX_REPORTED_IDS:
            self.dropped_ids.append(card_id)

    def as_dict(self) -> dict[str, Any]:
        return {
            "calls_touched": self.calls_touched,
            "records_dropped": self.records_dropped,
            "payloads_redacted": self.payloads_redacted,
            "fields_clamped": self.fields_clamped,
            "years_masked": self.years_masked,
            "dropped_ids": list(self.dropped_ids),
        }


class HindcastRedactor:
    """Scrubs query-tool responses down to what was knowable at the pivot.

    Attached to the run's :class:`~prime_radiant.tools.dispatcher.ToolContext`.
    The dispatcher's only knowledge of hindcasts is
    ``context.redactor.redact(name, response)`` — this class is the whole of
    the policy, and the tools package imports nothing from the trunk.

    The scrub is **structural, not semantic**: it walks the response and drops
    or clamps records by their dates and by the visibility of the card ids they
    name. It cannot read a card's prose and notice that a 1955 card's
    description mentions 1991 (see the module docstring's list of residual
    leaks).
    """

    def __init__(self, conn: Any, policy: HindcastPolicy) -> None:
        self.policy = policy
        self._conn = conn
        self._starts: dict[str, int | None] | None = None
        self.notes = _Notes()

    # -- card visibility ---------------------------------------------------- #

    @property
    def starts(self) -> dict[str, int | None]:
        """``card id → t_active_start``, read once per run."""
        if self._starts is None:
            starts: dict[str, int | None] = {}
            try:
                rows = self._conn.execute(
                    "SELECT id, t_active_start FROM cards"
                ).fetchall()
            except Exception:  # noqa: BLE001 — a thin corpus is a fact, not an error
                rows = []
            for card_id, start in rows:
                starts[str(card_id)] = _as_int(start)
            self._starts = starts
        return self._starts

    def card_visible(self, card_id: str) -> bool:
        """Was ``card_id`` a card that had begun by the pivot?

        Three cases:

        * a card the corpus carries — visible iff it had begun by the pivot;
        * an id that *looks* like a card (:data:`_CARD_PREFIXES`) but that the
          corpus does not carry — a dangling reference, treated as **not**
          visible. We cannot establish that it had begun, and its slug is
          usually a post-pivot year: a live 1963 run surfaced
          ``machine:astrazeneca-pharma-platform-1999`` as the target of an edge
          to a card nobody has written;
        * anything else — a property uri (``:motor-pull``), a path node, an
          edge id — passes through. This filter removes futures; it does not
          police ids.
        """
        if card_id in self.starts:
            return self.policy.visible(self.starts[card_id])
        if card_id.startswith(_CARD_PREFIXES):
            return False
        return True

    # -- the public seam ---------------------------------------------------- #

    def redact(self, tool_name: str, response: Any) -> Any:
        """Scrub one dispatched tool response. Never raises."""
        if not isinstance(response, Mapping) or "error" in response:
            return response
        if "result" not in response:
            return response
        before = (
            self.notes.records_dropped,
            self.notes.payloads_redacted,
            self.notes.fields_clamped,
        )
        try:
            scrubbed, drop = self._scrub(response["result"])
        except Exception:  # noqa: BLE001 — a redactor bug must not kill a run
            return response
        if drop:
            self.notes.payloads_redacted += 1
            self.notes.calls_touched += 1
            return {
                "error": {
                    "code": "hindcast_redacted",
                    "message": (
                        f"{tool_name}: this result is dated after the pivot year "
                        f"{self.policy.pivot_year} and has been withheld. Standing "
                        f"in {self.policy.pivot_year} you cannot see it."
                    ),
                }
            }
        if (
            self.notes.records_dropped,
            self.notes.payloads_redacted,
            self.notes.fields_clamped,
        ) != before:
            self.notes.calls_touched += 1
        return {**response, "result": scrubbed}

    # -- the walker --------------------------------------------------------- #

    def _scrub(self, value: Any) -> tuple[Any, bool]:
        """``(scrubbed value, drop)``. ``drop`` means "the caller must remove me"."""
        if isinstance(value, Mapping):
            return self._scrub_mapping(value)
        if isinstance(value, (list, tuple)):
            out = []
            for item in value:
                scrubbed, drop = self._scrub(item)
                if drop:
                    self.notes.records_dropped += 1
                    continue
                out.append(scrubbed)
            return out, False
        if isinstance(value, str) and not _is_node_id(value):
            masked, count = mask_post_pivot_years(value, self.policy.pivot_year)
            if count:
                self.notes.years_masked += count
                return masked, False
        return value, False

    def _scrub_mapping(self, record: Mapping[str, Any]) -> tuple[Any, bool]:
        pivot = self.policy.pivot_year

        # 1 — does this record name a card that had not begun by the pivot?
        for key in _ID_KEYS:
            candidate = record.get(key)
            if _is_node_id(candidate) and not self.card_visible(str(candidate)):
                self.notes.note_id(str(candidate))
                return None, True

        # 2 — is the record itself dated after the pivot?
        for key in _START_KEYS:
            year = _as_int(record.get(key))
            if year is not None and year > pivot:
                card_id = record.get("card_id") or record.get("id")
                if isinstance(card_id, str):
                    self.notes.note_id(card_id)
                return None, True

        out: dict[str, Any] = {}
        for key, value in record.items():
            # Ids pass through untouched. They were visibility-checked above,
            # and masking a year inside one would break the citation it carries.
            if key in _ID_KEYS or key == "edge_id":
                out[key] = value
                continue
            # 3 — clamp the parts of a surviving record that reach past the pivot.
            if key in _END_KEYS:
                clamped = self.policy.clamp_end(value)
                if clamped is not value:
                    self.notes.fields_clamped += 1
                out[key] = clamped
                continue
            if key in _REF_YEAR_KEYS and value is not None:
                self.notes.fields_clamped += 1
                out[key] = None
                continue
            if key == "succeeded_by" and _is_node_id(value):
                # Knowing what succeeds you is knowing your own future.
                if not self.card_visible(str(value)):
                    self.notes.fields_clamped += 1
                    out[key] = None
                    continue
            if key in _DATED_LIST_KEYS and isinstance(value, (list, tuple)):
                scrubbed, _ = self._scrub(value)
                out[key] = scrubbed
                continue
            scrubbed, drop = self._scrub(value)
            out[key] = None if drop else scrubbed
        return out, False


def build_policy(
    pivot_year: int | None,
    *,
    enabled: bool,
    drop_undated: bool = True,
) -> HindcastPolicy | None:
    """``HindcastPolicy`` when a run is a hindcast, ``None`` otherwise.

    A hindcast needs both halves: a pivot year to stand in, and a head (or a
    caller) that asked for the filter. ``ask`` resolves ``enabled`` from the
    head registry, so "off by default for normal asks" is a registry fact
    rather than a rule restated in the loop.
    """
    if pivot_year is None or not enabled:
        return None
    return HindcastPolicy(pivot_year=int(pivot_year), drop_undated=drop_undated)


__all__ = [
    "HindcastPolicy",
    "HindcastRedactor",
    "MAX_REPORTED_IDS",
    "build_policy",
    "filter_digests",
    "render_notice",
]
