"""The future slate — emergence and termination records on the Divergence Ledger.

The ledger's first five entries are *hindcast holdouts*: DM→LM items P1–P5,
sealed to be scored. This module adds the other direction, which is the point of
the project rather than a test of it — **what the corpus says is coming, and
what it says is going**:

``kind="emergence"``
    A machine that does not exist yet and the conditions under which it forms.
    It declares ``formed_on``: the machines it forms *on*. Those are real card
    ids — and, for a second-order candidate, :func:`candidate_ref` ids pointing
    at earlier sealed entries. That is what chains the slate: a 2140 machine may
    stand on a 2050 machine that itself does not exist yet, and the ledger
    records the dependency rather than hiding it inside prose.

``kind="termination"``
    A currently-active machine and the window in which it stops being one.
    ``mode`` says *how*: ``sublimation`` (it becomes infrastructure nobody
    names), ``zombie`` (it persists load-bearing but dead), ``succession`` (a
    named successor takes its function), ``rupture`` (it breaks).

Why these fields are top-level
------------------------------
The Atlas exporter reads ``registry.jsonl`` directly and renders the future
region of the map from it (plan §18.3 — *the map reaches ≥100 years past its
generation date … the future region is the prophecy zone*). A field it must
read is a field it must not have to dig for, so ``label``, ``domain``,
``formed_on``, ``window``, ``triggers``, ``claim``, ``discriminator``, ``mode``,
``target_card_id`` and ``successor_hint`` are columns of the sealed record, not
keys inside ``sidecar``. :mod:`.register` carries them; this module builds them.

Why the slate seals ``shape="dated"``
-------------------------------------
Every slate record makes a *dated* claim — ``window.opens_by`` is a year, and
the review date follows from ``window.closes_by``. §15.2 keeps dated bands legal
"where the register demands them", and the §15.2 vault rule has no input for a
dated entry: it publishes on its review date alone. The conditional half is not
discarded — the verified trigger set and the corpus-backed ``armed_fraction``
ride along in ``triggers`` / ``trigger_conditions`` — but it is *support* for a
dated window, not the claim itself. Sealing the slate as ``conditional`` would
vault all of it (a 2200 emergence cannot have 80% of its triggers already
holding in 2026, by construction), which would mean the ledger records the
project's central output and then refuses to show it. That is the failure §15.4
forbids, arrived at by arithmetic instead of by choice.

Nothing here judges whether a claim is *true* — that is the review pass's job at
the review date, decades out. What this module enforces is that the claim is
**judgeable**: it names a window, it names what would have to happen first, it
names what it stands on, and it names the observable that separates a hit from a
coincidence (:func:`quality_gate`).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Collection, Mapping, Sequence

from .chain import ChainReport, load_records, verify_chain
from .register import LedgerEntry, SealedRecord, default_registry_path

#: The two future-slate record kinds.
EMERGENCE = "emergence"
TERMINATION = "termination"
SLATE_KINDS: tuple[str, ...] = (EMERGENCE, TERMINATION)

#: Machines are social, not only technical (the corpus's own stance — half its
#: cards are churches, calendars, tribute systems and land trusts). An emergence
#: record must say which register of life it forms in.
DOMAINS: tuple[str, ...] = ("tech", "politics", "economy", "ecology", "culture")

#: How a machine stops being one. Not "dies": machines rarely die cleanly.
#:
#: ``sublimation``  it succeeds so completely it stops being visible as a machine
#: ``zombie``       it is dead as a project and still load-bearing as plumbing
#: ``succession``   a named successor takes over its function and lineage
#: ``rupture``      a tension discharges and it breaks
TERMINATION_MODES: tuple[str, ...] = (
    "sublimation",
    "zombie",
    "succession",
    "rupture",
)

#: Prefix marking a ``formed_on`` reference to another *sealed slate entry*
#: rather than to a card. Second-order machines form on first-order candidates,
#: and the reference has to survive into the ledger or the chain is only in the
#: prose.
CANDIDATE_PREFIX = "candidate:"

#: Card-id prefixes the corpus uses for nodes a machine can form on.
CARD_PREFIXES = ("machine:", "place:", "path:", "instance:")


@dataclass(frozen=True)
class Band:
    """One horizon band of the slate.

    The bands are chained: ``mid`` candidates may form on ``near`` candidates,
    ``far`` on either. ``register`` is the band's default prophetic voice —
    Seldon's actuarial calm while the corpus still has receipts, Toffler's waves
    where institutions are the subject, the visionary's salience bets past the
    point where extrapolation is the failure mode (the Jetsons test, §10).
    """

    key: str
    year_start: int
    year_end: int
    register: str
    rationale: str = ""

    def contains(self, year: int | None) -> bool:
        return year is not None and self.year_start <= int(year) <= self.year_end


BANDS: dict[str, Band] = {
    "near": Band(
        key="near",
        year_start=2030,
        year_end=2080,
        register="seldon",
        rationale=(
            "inside the corpus's own reach: LM-Dawn cards, loading tensions and "
            "the sealed DM→LM holdouts are live material, so the register that "
            "may date its claims is the honest one"
        ),
    ),
    "mid": Band(
        key="mid",
        year_start=2080,
        year_end=2200,
        register="toffler",
        rationale=(
            "past the cards but not past institutions: the question is which "
            "wave breaks over what, and who surfs it — and second-order "
            "machines form here, on near-band candidates"
        ),
    ),
    "far": Band(
        key="far",
        year_start=2200,
        year_end=2526,
        register="visionary",
        rationale=(
            "past the corpus's edge, extrapolation is the failure mode. What "
            "can still be said is the FUNCTION a machine must serve and the "
            "pressure that calls it forth — the niche, not its furniture"
        ),
    ),
}

#: Terminations are dated claims about machines that exist now, so they sit in
#: the near/mid span and take the actuarial register by default.
#: The termination band opens three years earlier than the emergence bands, and
#: the reason is empirical. Running the necrology over the whole living corpus,
#: 14 of 23 dropped records were dropped for one reason: the head answered
#: ``opens_by`` 2027–2029 and the floor was 2030. They were not bad records —
#: they were the fastest-moving machines in the corpus (ChatGPT, Claude, Gemini,
#: Netflix, Notion, Azure), for which "this ends inside five years" is the
#: honest reading, and the gate was refusing to hear it. A new machine needs
#: room to form before it can be claimed; an old one under load does not.
TERMINATION_BAND = Band(
    key="termination",
    year_start=2027,
    year_end=2200,
    register="seldon",
    rationale=(
        "a death window for a machine alive today is a dated claim about "
        "something with receipts; the far band would be a guess about a guess"
    ),
)


def band_for(key: str) -> Band:
    """Look up a band by key. ``termination`` resolves to :data:`TERMINATION_BAND`."""
    if key == TERMINATION_BAND.key:
        return TERMINATION_BAND
    try:
        return BANDS[key]
    except KeyError:
        raise ValueError(
            f"unknown band {key!r}; available: {list(BANDS)} + "
            f"{TERMINATION_BAND.key!r}"
        ) from None


# --------------------------------------------------------------------------- #
# References                                                                   #
# --------------------------------------------------------------------------- #


def candidate_ref(entry_id: str) -> str:
    """A ``formed_on`` reference to another sealed slate entry."""
    text = str(entry_id).strip()
    if not text:
        raise ValueError("candidate_ref needs a sealed entry id")
    return text if text.startswith(CANDIDATE_PREFIX) else f"{CANDIDATE_PREFIX}{text}"


def is_candidate_ref(value: Any) -> bool:
    return isinstance(value, str) and value.startswith(CANDIDATE_PREFIX)


def is_card_ref(value: Any) -> bool:
    return isinstance(value, str) and value.startswith(CARD_PREFIXES)


def resolve_candidate_ref(value: str) -> str:
    """The sealed ``entry_id`` a candidate reference points at."""
    return str(value)[len(CANDIDATE_PREFIX) :] if is_candidate_ref(value) else str(value)


# --------------------------------------------------------------------------- #
# Field shaping                                                                #
# --------------------------------------------------------------------------- #

#: The §15.1 window keys, carried alongside ``opens_by`` / ``closes_by`` so the
#: WS3 review pass keeps finding the discriminator where it already looks for it
#: (``review.py`` reads ``record.window["counterfactual_discriminator"]``).
_LEVERAGE_KEYS = (
    "opening_signal",
    "matched_intervention",
    "closing_condition",
    "counterfactual_discriminator",
)


def build_window(
    opens_by: int | None,
    closes_by: int | None = None,
    *,
    leverage: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """The slate's window block: a dated span, plus the §15.1 leverage keys.

    ``opens_by`` / ``closes_by`` are the Atlas contract — the years the map
    places the record between. The leverage keys are the prophecy head's own
    window, kept in the same dict rather than moved aside: two windows in two
    places would drift, and the review pass reads this one.
    """
    window: dict[str, Any] = {
        "opens_by": int(opens_by) if opens_by is not None else None,
        "closes_by": int(closes_by) if closes_by is not None else None,
    }
    for key in _LEVERAGE_KEYS:
        value = (leverage or {}).get(key)
        window[key] = value.strip() if isinstance(value, str) and value.strip() else None
    return window


def compact_triggers(trigger_conditions: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """``triggers`` — the Atlas-facing projection of the verified trigger set.

    ``trigger_conditions`` keeps the head's full verification record (what
    vouched each signal, what the model *claimed* about arming versus what the
    corpus backs). ``triggers`` is what a map label needs: the observable, the
    value it fires at, and whether it holds today.
    """
    out: list[dict[str, Any]] = []
    for trigger in trigger_conditions or ():
        if not isinstance(trigger, Mapping):
            continue
        signal = str(trigger.get("signal") or trigger.get("condition") or "").strip()
        if not signal:
            continue
        out.append(
            {
                "signal": signal,
                "threshold": trigger.get("threshold"),
                "armed": bool(trigger.get("currently_armed")),
                "vouched_by": trigger.get("vouched_by"),
            }
        )
    return out


_LABEL_PUNCT_RE = re.compile(r"[^a-z0-9]+")


def normalise_label(label: Any) -> str:
    """Comparison form of a label — case, punctuation and spacing collapsed.

    Duplicate detection has to survive "The Bioregional Compute Commons" versus
    "Bioregional Compute Commons": a slate that names the same machine twice is
    padding its own count, which is the one dishonesty a quota invites.
    """
    return _LABEL_PUNCT_RE.sub(" ", str(label or "").lower()).strip()


def review_date_for(window: Mapping[str, Any], *, band: Band) -> str:
    """When this record comes up for judgement: the year its window closes.

    ``closes_by`` is the claim's own deadline — past it, the record is either
    right, wrong, or (Rao's characteristic failure) about something that stopped
    mattering. Absent one, the band's end stands in, because an entry with no
    review date can never be judged and would defeat the ledger.
    """
    closes = window.get("closes_by")
    opens = window.get("opens_by")
    year = closes if isinstance(closes, int) else None
    if year is None and isinstance(opens, int):
        year = min(opens + 20, band.year_end)
    return f"{int(year or band.year_end)}-12-31"


# --------------------------------------------------------------------------- #
# Building entries                                                             #
# --------------------------------------------------------------------------- #


def _clean(value: Any) -> str | None:
    text = " ".join(str(value or "").split())
    return text or None


def _provenance(result: Any, extra: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return {
        "trace_id": getattr(result, "trace_id", None),
        "trace_path": getattr(result, "trace_path", None),
        "provider": getattr(result, "provider", None),
        "model": getattr(result, "model", None),
        "context_assembler": getattr(result, "context_assembler", None),
        **dict(extra or {}),
    }


def _base_fields(
    *,
    entry_id: str,
    kind: str,
    text: str,
    window: Mapping[str, Any],
    band: Band,
    result: Any = None,
    sidecar: Mapping[str, Any] | None = None,
    claim: str | None = None,
    discriminator: str | None = None,
    triggers: Sequence[Mapping[str, Any]] | None = None,
    armed_fraction: float | None = None,
    probability: float | None = None,
    cited_card_ids: Sequence[str] = (),
    atlas_view: str | None = None,
    source: Mapping[str, Any] | None = None,
    notes: str | None = None,
) -> dict[str, Any]:
    sidecar = dict(sidecar or (getattr(result, "sidecar", None) or {}))
    verified = list(sidecar.get("trigger_conditions") or [])
    compact = list(triggers) if triggers is not None else compact_triggers(verified)
    window_block = dict(window)
    return {
        "entry_id": entry_id,
        "kind": kind,
        "text": text,
        "head": getattr(result, "head", None) or sidecar.get("head") or "prophecy",
        "register": sidecar.get("register") or band.register,
        "grammar_id": (sidecar.get("ontological_path") or {}).get("grammar")
        if isinstance(sidecar.get("ontological_path"), Mapping)
        else None,
        "atlas_view": atlas_view or sidecar.get("atlas_view"),
        "corpus_manifest_hash": getattr(result, "corpus_manifest_hash", None),
        "sidecar": sidecar,
        # Dated: the claim is a window of years. See the module docstring.
        "shape": "dated",
        "trigger_conditions": verified,
        "triggers": compact,
        "armed_fraction": (
            float(armed_fraction)
            if armed_fraction is not None
            else sidecar.get("armed_fraction")
        ),
        "window": window_block,
        "probability": probability,
        "horizon_year": window_block.get("opens_by"),
        "review_date": review_date_for(window_block, band=band),
        "claim": _clean(claim),
        "discriminator": _clean(discriminator)
        or _clean(window_block.get("counterfactual_discriminator")),
        "cited_card_ids": list(cited_card_ids),
        "source": _provenance(result, source),
        "notes": notes,
    }


def emergence_entry(
    *,
    entry_id: str,
    label: str,
    text: str,
    domain: str,
    formed_on: Sequence[str],
    opens_by: int,
    closes_by: int | None = None,
    band: Band | str = "near",
    claim: str | None = None,
    discriminator: str | None = None,
    leverage: Mapping[str, Any] | None = None,
    result: Any = None,
    sidecar: Mapping[str, Any] | None = None,
    triggers: Sequence[Mapping[str, Any]] | None = None,
    armed_fraction: float | None = None,
    probability: float | None = None,
    cited_card_ids: Sequence[str] = (),
    atlas_view: str | None = None,
    source: Mapping[str, Any] | None = None,
    notes: str | None = None,
) -> LedgerEntry:
    """A machine that does not exist yet, and what it forms on."""
    band_obj = band if isinstance(band, Band) else band_for(str(band))
    window = build_window(opens_by, closes_by, leverage=leverage)
    fields = _base_fields(
        entry_id=entry_id,
        kind=EMERGENCE,
        text=text,
        window=window,
        band=band_obj,
        result=result,
        sidecar=sidecar,
        claim=claim,
        discriminator=discriminator,
        triggers=triggers,
        armed_fraction=armed_fraction,
        probability=probability,
        cited_card_ids=cited_card_ids,
        atlas_view=atlas_view,
        source={"band": band_obj.key, **dict(source or {})},
        notes=notes,
    )
    fields.update(
        {
            "label": _clean(label),
            "domain": _clean(domain),
            "formed_on": [str(f) for f in formed_on or () if str(f).strip()],
        }
    )
    return LedgerEntry.model_validate(fields)


def termination_entry(
    *,
    entry_id: str,
    target_card_id: str,
    label: str,
    text: str,
    mode: str,
    opens_by: int,
    closes_by: int | None = None,
    successor_hint: str | None = None,
    band: Band | str = "termination",
    claim: str | None = None,
    discriminator: str | None = None,
    leverage: Mapping[str, Any] | None = None,
    result: Any = None,
    sidecar: Mapping[str, Any] | None = None,
    triggers: Sequence[Mapping[str, Any]] | None = None,
    armed_fraction: float | None = None,
    probability: float | None = None,
    cited_card_ids: Sequence[str] = (),
    atlas_view: str | None = None,
    source: Mapping[str, Any] | None = None,
    notes: str | None = None,
) -> LedgerEntry:
    """A machine alive today, and the window in which it stops being one."""
    band_obj = band if isinstance(band, Band) else band_for(str(band))
    window = build_window(opens_by, closes_by, leverage=leverage)
    fields = _base_fields(
        entry_id=entry_id,
        kind=TERMINATION,
        text=text,
        window=window,
        band=band_obj,
        result=result,
        sidecar=sidecar,
        claim=claim,
        discriminator=discriminator,
        triggers=triggers,
        armed_fraction=armed_fraction,
        probability=probability,
        cited_card_ids=cited_card_ids,
        atlas_view=atlas_view,
        source={"band": band_obj.key, **dict(source or {})},
        notes=notes,
    )
    fields.update(
        {
            "label": _clean(label),
            "target_card_id": _clean(target_card_id),
            "mode": _clean(mode),
            "successor_hint": _clean(successor_hint),
        }
    )
    return LedgerEntry.model_validate(fields)


# --------------------------------------------------------------------------- #
# The quality gate                                                             #
# --------------------------------------------------------------------------- #

#: The trunk's placeholder when a head ran out of turns without answering. It is
#: not a weak prophecy, it is an absent one — §15.4 protects wrong claims, not
#: missing ones.
_NO_ANSWER_MARKER = "produced no final answer"

#: Shortest pronouncement worth sealing. Below this the model emitted a stub.
MIN_TEXT_CHARS = 120

#: Shortest usable discriminator. A one-word "yes" separates nothing.
MIN_DISCRIMINATOR_CHARS = 20


@dataclass(frozen=True)
class GateResult:
    """Why a record was or was not sealed."""

    ok: bool
    failures: tuple[str, ...] = ()

    def __bool__(self) -> bool:  # pragma: no cover - convenience only
        return self.ok


def quality_gate(
    entry: LedgerEntry,
    *,
    band: Band | str,
    seen_labels: Collection[str] = (),
    known_card_ids: Collection[str] | None = None,
    known_entry_ids: Collection[str] = (),
) -> GateResult:
    """Is this record judgeable? Returns every reason it is not.

    Six checks, one per way a slate record can be unfalsifiable:

    1. **there is a pronouncement** — non-empty, not the trunk's no-answer
       placeholder, not a stub;
    2. **it is grounded** — at least one corpus-vouched card id. A prophecy
       about nothing in the model is a horoscope;
    3. **its window is sane** — ``opens_by`` inside the band, ``closes_by``
       after it and no later than the band's end;
    4. **its label is new** — no second record for the same machine;
    5. **it has a discriminator** — the §15.1 observable separating a hit from
       a coincidence;
    6. **its kind's own fields hold** — an emergence stands on something
       (``formed_on``, every reference resolving to a real card or an
       already-sealed candidate) in a real domain; a termination names a live
       target card and a mode from the enum.

    ``known_card_ids=None`` skips the resolution half of check 2/6 (used by the
    offline tests, where there is no corpus to resolve against).
    """
    band_obj = band if isinstance(band, Band) else band_for(str(band))
    failures: list[str] = []

    text = (entry.text or "").strip()
    if not text:
        failures.append("empty pronouncement")
    elif _NO_ANSWER_MARKER in text:
        failures.append("the head ran out of turns without answering")
    elif len(text) < MIN_TEXT_CHARS:
        failures.append(
            f"pronouncement is {len(text)} chars; below the {MIN_TEXT_CHARS}-char "
            "floor this is a stub, not a prophecy"
        )

    if not entry.claim:
        failures.append("no one-sentence claim to judge at review time")

    vouched = [c for c in entry.cited_card_ids if is_card_ref(c)]
    if known_card_ids is not None:
        vouched = [c for c in vouched if c in known_card_ids]
    if not vouched:
        failures.append("no corpus-vouched citation: the record stands on nothing")

    opens = (entry.window or {}).get("opens_by")
    closes = (entry.window or {}).get("closes_by")
    if not isinstance(opens, int):
        failures.append("window has no opens_by year")
    elif not band_obj.contains(opens):
        failures.append(
            f"opens_by {opens} is outside the {band_obj.key} band "
            f"({band_obj.year_start}–{band_obj.year_end})"
        )
    if closes is not None:
        if not isinstance(closes, int):
            failures.append("closes_by is not a year")
        elif isinstance(opens, int) and closes <= opens:
            failures.append(f"closes_by {closes} does not follow opens_by {opens}")
        elif closes > band_obj.year_end:
            failures.append(
                f"closes_by {closes} runs past the {band_obj.key} band's end "
                f"({band_obj.year_end})"
            )

    key = normalise_label(entry.label)
    if not key:
        failures.append("no label")
    elif key in {normalise_label(s) for s in seen_labels}:
        failures.append(f"duplicate label {entry.label!r}")

    discriminator = (entry.discriminator or "").strip()
    if not discriminator:
        failures.append("no counterfactual discriminator (§15.1)")
    elif len(discriminator) < MIN_DISCRIMINATOR_CHARS:
        failures.append(
            f"discriminator is {len(discriminator)} chars — too short to "
            "separate 'it worked' from 'it would have happened anyway'"
        )

    if entry.kind == EMERGENCE:
        if entry.domain not in DOMAINS:
            failures.append(
                f"domain {entry.domain!r} is not one of {list(DOMAINS)}"
            )
        if not entry.formed_on:
            failures.append("formed_on is empty: nothing for this machine to form on")
        else:
            unresolved = [
                ref
                for ref in entry.formed_on
                if not (
                    (is_candidate_ref(ref) and resolve_candidate_ref(ref) in set(known_entry_ids))
                    or (
                        is_card_ref(ref)
                        and (known_card_ids is None or ref in known_card_ids)
                    )
                )
            ]
            if unresolved:
                failures.append(
                    "formed_on references nothing the ledger or corpus knows: "
                    + ", ".join(sorted(unresolved)[:4])
                )
    elif entry.kind == TERMINATION:
        if not entry.target_card_id:
            failures.append("no target_card_id: a termination must name what dies")
        elif known_card_ids is not None and entry.target_card_id not in known_card_ids:
            failures.append(
                f"target_card_id {entry.target_card_id!r} is not a card in this corpus"
            )
        if entry.mode not in TERMINATION_MODES:
            failures.append(
                f"mode {entry.mode!r} is not one of {list(TERMINATION_MODES)}"
            )
        # A termination's window IS the deliverable: the reader's question is
        # "when is this machine likely to end, and how wide is the range?".
        # ``opens_by`` alone answers the first half and silently drops the
        # second, leaving an open-ended claim that no outcome can miss. The
        # general window check above tolerates a missing ``closes_by`` because
        # an emergence can honestly be open-ended; a death range cannot.
        if closes is None:
            failures.append(
                "no closes_by: a death window needs both bounds, or it is not "
                "a range and cannot be wrong"
            )
    else:
        failures.append(f"{entry.kind!r} is not a slate kind {list(SLATE_KINDS)}")

    return GateResult(ok=not failures, failures=tuple(failures))


# --------------------------------------------------------------------------- #
# Reading the slate back                                                       #
# --------------------------------------------------------------------------- #


def load_slate(
    registry_path: Path | str | None = None, *, root: Path | str | None = None
) -> list[SealedRecord]:
    """Every sealed emergence/termination record, in chain order."""
    path = Path(registry_path) if registry_path else default_registry_path(root)
    return [
        SealedRecord.model_validate(r)
        for r in load_records(path)
        if r.get("kind") in SLATE_KINDS
    ]


def chain_prefix(path: Path | str, count: int) -> list[str]:
    """``record_hash`` of the first ``count`` records — the untouched prefix.

    Sealing appends. Before and after a batch, the first N hashes must be
    identical: that is the check that a run which *extended* the ledger did not
    quietly *edit* it.
    """
    return [str(r.get("record_hash")) for r in load_records(path)[:count]]


def assert_prefix_intact(path: Path | str, expected: Sequence[str]) -> None:
    """Raise unless the ledger still opens with exactly ``expected``."""
    actual = chain_prefix(path, len(expected))
    if actual != list(expected):
        raise RuntimeError(
            f"{path}: the first {len(expected)} sealed record(s) changed. "
            "The ledger is append-only; a batch may extend it and may never "
            f"rewrite it.\n  expected: {list(expected)}\n  actual:   {actual}"
        )


def formation_chains(records: Sequence[SealedRecord]) -> dict[str, list[str]]:
    """``entry_id`` → the sealed entry ids it forms on (second-order edges only).

    Card ids are dropped: this is the graph *inside* the slate, the answer to
    "which of these hypothetical machines stands on which other hypothetical
    machine".
    """
    by_id = {r.entry_id for r in records}
    chains: dict[str, list[str]] = {}
    for record in records:
        parents = [
            resolve_candidate_ref(ref)
            for ref in (record.formed_on or [])
            if is_candidate_ref(ref) and resolve_candidate_ref(ref) in by_id
        ]
        if parents:
            chains[record.entry_id] = parents
    return chains


def slate_summary(records: Sequence[SealedRecord]) -> dict[str, Any]:
    """Counts a reader (or a commit message) needs: bands, kinds, domains, modes."""
    bands = Counter(str((r.source or {}).get("band") or "?") for r in records)
    return {
        "total": len(records),
        "by_kind": dict(Counter(r.kind for r in records)),
        "by_band": dict(bands),
        "by_domain": dict(
            Counter(r.domain for r in records if r.kind == EMERGENCE and r.domain)
        ),
        "by_mode": dict(
            Counter(r.mode for r in records if r.kind == TERMINATION and r.mode)
        ),
        "second_order": len(formation_chains(records)),
        "earliest_opens_by": min(
            (
                (r.window or {}).get("opens_by")
                for r in records
                if isinstance((r.window or {}).get("opens_by"), int)
            ),
            default=None,
        ),
        "latest_closes_by": max(
            (
                (r.window or {}).get("closes_by")
                for r in records
                if isinstance((r.window or {}).get("closes_by"), int)
            ),
            default=None,
        ),
    }


# --------------------------------------------------------------------------- #
# CLI                                                                          #
# --------------------------------------------------------------------------- #


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m prime_radiant.divergence.future",
        description=(
            "Inspect the future slate on the Divergence Ledger: chain integrity, "
            "counts per band, and the second-order formation chains."
        ),
    )
    parser.add_argument("--registry", help="registry path (default: data/ledger/registry.jsonl)")
    parser.add_argument(
        "--json", action="store_true", help="emit the summary as JSON and nothing else"
    )
    parser.add_argument(
        "--chains", action="store_true", help="list which candidate forms on which"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    path = Path(args.registry) if args.registry else default_registry_path()

    report: ChainReport = verify_chain(path)
    records = load_slate(path) if report.ok else []
    summary = {
        "registry": str(path),
        "chain_ok": report.ok,
        "chain_records": report.count,
        "chain_reason": report.reason,
        **slate_summary(records),
    }
    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0 if report.ok else 1

    if not report.ok:
        print(
            f"BROKEN  {report.path}:{report.first_bad_line}: {report.reason}",
            file=sys.stderr,
        )
        return 1
    print(f"OK  {report.count} sealed record(s), chain intact: {path}")
    print(
        f"    slate: {summary['total']} "
        f"({', '.join(f'{k}={v}' for k, v in sorted(summary['by_kind'].items()))})"
    )
    print(f"    bands: {summary['by_band']}")
    if summary["by_domain"]:
        print(f"    domains: {summary['by_domain']}")
    if summary["by_mode"]:
        print(f"    modes: {summary['by_mode']}")
    print(
        f"    span: {summary['earliest_opens_by']} → {summary['latest_closes_by']}; "
        f"{summary['second_order']} record(s) form on another candidate"
    )
    if args.chains:
        for child, parents in sorted(formation_chains(records).items()):
            print(f"    {child}\n        ← {', '.join(parents)}")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entrypoint
    raise SystemExit(main())


__all__ = [
    "BANDS",
    "CANDIDATE_PREFIX",
    "CARD_PREFIXES",
    "DOMAINS",
    "EMERGENCE",
    "MIN_DISCRIMINATOR_CHARS",
    "MIN_TEXT_CHARS",
    "SLATE_KINDS",
    "TERMINATION",
    "TERMINATION_BAND",
    "TERMINATION_MODES",
    "Band",
    "GateResult",
    "assert_prefix_intact",
    "band_for",
    "build_window",
    "candidate_ref",
    "chain_prefix",
    "compact_triggers",
    "emergence_entry",
    "formation_chains",
    "is_candidate_ref",
    "is_card_ref",
    "load_slate",
    "main",
    "normalise_label",
    "quality_gate",
    "resolve_candidate_ref",
    "review_date_for",
    "slate_summary",
    "termination_entry",
]
