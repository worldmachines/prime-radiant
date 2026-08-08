"""The periodic review pass — the Divergence Ledger's verdict half (WS3).

Plan §8: *periodic pass (quarterly) — for each due entry, pull current state,
compare against bands → verdict. Irrelevance test: the question's salience
series (WS2) collapsed below threshold → RENDERED_IRRELEVANT regardless of
correctness. Verdicts append to ``data/ledger/verdicts.jsonl``; misses feed card
revisions through the existing proposal lifecycle (human-gated).*

Four verdicts
-------------
``RIGHT`` / ``WRONG`` / ``RENDERED_IRRELEVANT`` / ``PENDING``.

The third is the one that makes this a *Divergence* ledger rather than a
scoreboard. Rao's characteristic failure is not being wrong — it is prophesying
about something that stopped mattering (the Jetsons test). An entry whose
question has collapsed out of salience is judged irrelevant *regardless of
correctness*, because a right answer to a dead question is not a success.

Two injected seams
------------------
``salience_lookup``
    WS2's Salience Observatory does not exist yet. The default returns
    ``unavailable``, the verdict falls back to correctness-only, and the
    caveat is written into the record — so a later reader can tell a
    "not irrelevant" from a "never checked".
``outcome_lookup``
    §8's intake — "start manual; automate later". The default returns nothing,
    so a due entry with no evidence resolves ``PENDING`` rather than being
    guessed at. Silence is not a verdict.

The counterfactual discriminator (§15.1)
----------------------------------------
The operator's fourth problem is *discriminating causal effect from change that
would have happened anyway*. The sealed window block carries the discriminator
question; the review pass asks it at verdict time and records the answer state.
A ``RIGHT`` verdict whose discriminator is unanswered is still ``RIGHT``, but it
carries an explicit caveat: the entry was correct, and we do not know whether the
model's mechanism is why.

Failure as material (§15.4)
---------------------------
Every ``WRONG`` verdict emits a structured ``miss_analysis``: what diverged,
which cards and claims are implicated, and the pointer into the proposal
lifecycle (`docs/CARD_TO_KG.md` §14.1) where the revision gets proposed and
human-gated. Misses are the project's primary learning input and are never
deleted, buried, or amended away — the ledger is append-only, so a later
correction is a new record, not an erasure.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Literal, Mapping, Sequence

from pydantic import BaseModel, Field

from .chain import (
    ChainReport,
    ChainTip,
    append_record,
    link_record,
    load_records,
    read_tip,
    verify_chain,
)
from .register import SealedRecord, default_registry_path, load_sealed

Verdict = Literal["RIGHT", "WRONG", "RENDERED_IRRELEVANT", "PENDING"]

RIGHT = "RIGHT"
WRONG = "WRONG"
RENDERED_IRRELEVANT = "RENDERED_IRRELEVANT"
PENDING = "PENDING"

#: Verdicts that close an entry. ``PENDING`` does not, so an entry keeps coming
#: back each quarter until it actually resolves.
TERMINAL_VERDICTS = frozenset({RIGHT, WRONG, RENDERED_IRRELEVANT})

DEFAULT_VERDICTS_PATH = Path("data/ledger/verdicts.jsonl")

# --- caveat codes (stable strings; they are read by later tooling) ---------- #
CAVEAT_SALIENCE_UNAVAILABLE = "salience_unavailable"
CAVEAT_NO_INTAKE = "no_intake_evidence"
CAVEAT_CRITERIA_UNDETERMINED = "criteria_undetermined"
CAVEAT_DISCRIMINATOR_UNANSWERED = "discriminator_unanswered"
CAVEAT_NO_DISCRIMINATOR = "no_discriminator_sealed"
CAVEAT_VAULTED_AT_SEAL = "entry_was_vaulted_at_seal"

# --- discriminator answer states ------------------------------------------- #
DISC_UNANSWERED = "unanswered"
DISC_SUPPORTS_CAUSAL = "supports_causal_effect"
DISC_WOULD_HAVE_ANYWAY = "would_have_happened_anyway"
DISC_INCONCLUSIVE = "inconclusive"

_DISC_STATES = {
    DISC_UNANSWERED,
    DISC_SUPPORTS_CAUSAL,
    DISC_WOULD_HAVE_ANYWAY,
    DISC_INCONCLUSIVE,
}

#: Where a WRONG verdict's revision is filed. Human-gated, per §8.
PROPOSAL_LIFECYCLE_HINT = (
    "file the implicated revisions as proposals (docs/CARD_TO_KG.md §14.1: "
    "proposed → drafting → drafted → reviewed → integrated). Never auto-merge; "
    "a miss is evidence, not an instruction."
)


class SalienceReading(BaseModel):
    """What WS2 (or a stand-in) says about the question's salience."""

    #: ``alive`` | ``collapsed`` | ``unavailable``
    status: str = "unavailable"
    concept: str | None = None
    value: float | None = None
    threshold: float | None = None
    rationale: str | None = None
    source: str | None = None

    @property
    def collapsed(self) -> bool:
        return self.status == "collapsed"

    @property
    def available(self) -> bool:
        return self.status in {"alive", "collapsed"}


class Outcome(BaseModel):
    """Intake: what the world actually did, for one sealed entry.

    §8's intake is manual to start with, so this is the hand-filled shape a
    reviewer supplies. ``criteria_met=None`` means "evidence gathered, verdict
    not determinable" — distinct from "no evidence", and it keeps the entry
    ``PENDING`` rather than forcing a coin-flip.
    """

    resolved: bool = True
    criteria_met: bool | None = None
    observed: dict[str, Any] = Field(default_factory=dict)
    evidence: list[dict[str, Any]] = Field(default_factory=list)
    discriminator_answer: str | None = None
    discriminator_answer_state: str = DISC_UNANSWERED
    what_diverged: str | None = None
    implicated_card_ids: list[str] = Field(default_factory=list)
    implicated_claims: list[str] = Field(default_factory=list)
    notes: str | None = None


class VerdictRecord(BaseModel):
    """One line of ``verdicts.jsonl``, as written."""

    # --- chain ------------------------------------------------------------- #
    seq: int
    prev_hash: str
    record_hash: str

    # --- what was judged ---------------------------------------------------- #
    entry_id: str
    entry_seq: int
    #: Binds the verdict to the exact sealed content. If the registry line were
    #: ever altered, its content hash would no longer match this one.
    entry_content_hash: str
    corpus_manifest_hash: str | None = None
    review_date: str
    reviewed_at: str

    # --- the verdict --------------------------------------------------------- #
    verdict: str
    rationale: str
    evidence: list[dict[str, Any]] = Field(default_factory=list)
    observed: dict[str, Any] = Field(default_factory=dict)
    caveats: list[str] = Field(default_factory=list)

    # --- §15.1 counterfactual discriminator ---------------------------------- #
    discriminator: dict[str, Any] = Field(default_factory=dict)

    # --- §8 irrelevance test -------------------------------------------------- #
    salience: dict[str, Any] = Field(default_factory=dict)

    # --- §15.4 failure as material -------------------------------------------- #
    miss_analysis: dict[str, Any] | None = None


# --------------------------------------------------------------------------- #
# Default (unwired) lookups                                                    #
# --------------------------------------------------------------------------- #


def default_salience_lookup(record: SealedRecord) -> SalienceReading:
    """WS2 is not built. Say so, loudly and in the record."""
    return SalienceReading(
        status="unavailable",
        rationale=(
            "WS2 Salience Observatory (plan §7) is not built: no salience series "
            "exists for this entry's concepts, so the irrelevance test could not "
            "run and this verdict rests on correctness alone."
        ),
        source="default_salience_lookup",
    )


def default_outcome_lookup(record: SealedRecord) -> Outcome | None:
    """§8's intake is manual and empty by default."""
    return None


SalienceLookup = Callable[[SealedRecord], "SalienceReading | Mapping[str, Any] | str | None"]
OutcomeLookup = Callable[[SealedRecord], "Outcome | Mapping[str, Any] | None"]


def _coerce_salience(value: Any) -> SalienceReading:
    if value is None:
        return SalienceReading(status="unavailable")
    if isinstance(value, SalienceReading):
        return value
    if isinstance(value, str):
        return SalienceReading(status=value)
    if isinstance(value, Mapping):
        return SalienceReading.model_validate(dict(value))
    raise TypeError(f"salience_lookup returned an unusable value: {value!r}")


def _coerce_outcome(value: Any) -> Outcome | None:
    if value is None:
        return None
    if isinstance(value, Outcome):
        return value
    if isinstance(value, Mapping):
        return Outcome.model_validate(dict(value))
    raise TypeError(f"outcome_lookup returned an unusable value: {value!r}")


# --------------------------------------------------------------------------- #
# The verdict                                                                  #
# --------------------------------------------------------------------------- #


def _discriminator_block(
    record: SealedRecord, outcome: Outcome | None
) -> tuple[dict[str, Any], list[str]]:
    """Ask the §15.1 counterfactual-discriminator question; record the answer."""
    window = record.window or {}
    question = window.get("counterfactual_discriminator")
    caveats: list[str] = []

    state = (outcome.discriminator_answer_state if outcome else DISC_UNANSWERED) or DISC_UNANSWERED
    if state not in _DISC_STATES:
        state = DISC_INCONCLUSIVE
    answer = outcome.discriminator_answer if outcome else None

    if not question:
        caveats.append(CAVEAT_NO_DISCRIMINATOR)
        state = DISC_UNANSWERED
    elif state == DISC_UNANSWERED:
        caveats.append(CAVEAT_DISCRIMINATOR_UNANSWERED)

    return (
        {
            "question": question,
            "asked": bool(question),
            "answer": answer,
            "answer_state": state,
            "window_closing_condition": window.get("closing_condition"),
        },
        caveats,
    )


def _miss_analysis(
    record: SealedRecord,
    outcome: Outcome | None,
    discriminator: Mapping[str, Any],
) -> dict[str, Any]:
    """The §15.4 learning artifact. A stub — structured, not yet analysed."""
    sidecar = record.sidecar or {}
    implicated_cards = list(outcome.implicated_card_ids if outcome else []) or list(
        record.cited_card_ids
    )
    return {
        "status": "stub",
        "what_diverged": (outcome.what_diverged if outcome else None)
        or (
            "the sealed resolution criteria were not met; the specific point of "
            "divergence has not yet been analysed"
        ),
        "expected": {
            "resolution_criteria": list(record.resolution_criteria),
            "tolerance_bands": list(record.tolerance_bands),
            "probability": record.probability,
            "trigger_conditions": list(record.trigger_conditions),
        },
        "observed": dict(outcome.observed) if outcome else {},
        "implicated_card_ids": implicated_cards,
        "implicated_claims": list(outcome.implicated_claims if outcome else []),
        "implicated_prime_movers": list(sidecar.get("prime_movers") or []),
        "implicated_tensions": list(sidecar.get("tensions") or []),
        "corpus_manifest_hash": record.corpus_manifest_hash,
        "discriminator": dict(discriminator),
        "next_step": PROPOSAL_LIFECYCLE_HINT,
        "retention": (
            "primary learning input (plan §15.4) — this record is never deleted, "
            "buried, or amended; corrections are appended as new records"
        ),
    }


def judge(
    record: SealedRecord,
    *,
    now: datetime,
    salience_lookup: SalienceLookup = default_salience_lookup,
    outcome_lookup: OutcomeLookup = default_outcome_lookup,
) -> dict[str, Any]:
    """Decide one entry's verdict. Pure: no I/O, no chain fields.

    Order matters. The irrelevance test runs **first** and wins outright —
    §8 says "regardless of correctness". Only if the question is still alive
    (or salience is unknown) does correctness get consulted.
    """
    salience = _coerce_salience(salience_lookup(record))
    outcome = _coerce_outcome(outcome_lookup(record))
    discriminator, caveats = _discriminator_block(record, outcome)

    if record.status == "vaulted":
        # A vaulted entry is still reviewed — it was sealed, so it is judged.
        # The caveat keeps the visibility state attached to the verdict.
        caveats.append(CAVEAT_VAULTED_AT_SEAL)

    if salience.collapsed:
        verdict = RENDERED_IRRELEVANT
        rationale = salience.rationale or (
            "the question's salience series collapsed below threshold: the entry "
            "is judged irrelevant regardless of correctness (plan §8)"
        )
    else:
        if not salience.available:
            caveats.append(CAVEAT_SALIENCE_UNAVAILABLE)
        if outcome is None or not outcome.resolved:
            verdict = PENDING
            rationale = (
                "no intake evidence for this entry: it is due for review but "
                "unresolved. §8's currency intake is manual and has not supplied "
                "an outcome."
                if outcome is None
                else "intake reports the entry has not resolved yet."
            )
            if outcome is None:
                caveats.append(CAVEAT_NO_INTAKE)
        elif outcome.criteria_met is None:
            verdict = PENDING
            rationale = (
                "evidence was gathered but does not determine whether the sealed "
                "resolution criteria were met."
            )
            caveats.append(CAVEAT_CRITERIA_UNDETERMINED)
        elif outcome.criteria_met:
            verdict = RIGHT
            rationale = (
                "the sealed resolution criteria were met within the sealed "
                "tolerance bands."
            )
        else:
            verdict = WRONG
            rationale = (
                "the sealed resolution criteria were not met within the sealed "
                "tolerance bands."
            )
        if outcome is not None and outcome.notes:
            rationale = f"{rationale} {outcome.notes}"

    # Dedupe while preserving order — caveats are read as a set of flags but
    # their order is the order they were noticed in.
    seen: dict[str, None] = {}
    for caveat in caveats:
        seen.setdefault(caveat, None)

    payload: dict[str, Any] = {
        "entry_id": record.entry_id,
        "entry_seq": record.seq,
        "entry_content_hash": record.content_hash,
        "corpus_manifest_hash": record.corpus_manifest_hash,
        "review_date": record.review_date,
        "reviewed_at": now.astimezone(timezone.utc).isoformat(),
        "verdict": verdict,
        "rationale": rationale,
        "evidence": list(outcome.evidence) if outcome else [],
        "observed": dict(outcome.observed) if outcome else {},
        "caveats": list(seen),
        "discriminator": discriminator,
        "salience": salience.model_dump(),
        "miss_analysis": None,
    }
    if verdict == WRONG:
        payload["miss_analysis"] = _miss_analysis(record, outcome, discriminator)
    return payload


# --------------------------------------------------------------------------- #
# The pass                                                                     #
# --------------------------------------------------------------------------- #


def latest_verdicts(verdicts_path: Path | str) -> dict[str, dict[str, Any]]:
    """Most recent verdict per entry id."""
    latest: dict[str, dict[str, Any]] = {}
    for row in load_records(verdicts_path):
        entry_id = row.get("entry_id")
        if isinstance(entry_id, str):
            latest[entry_id] = row
    return latest


class ReviewReport(BaseModel):
    """What one review pass did."""

    reviewed_at: str
    dry_run: bool
    due_count: int
    skipped_closed: int = 0
    verdicts: list[VerdictRecord] = Field(default_factory=list)

    @property
    def counts(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for v in self.verdicts:
            out[v.verdict] = out.get(v.verdict, 0) + 1
        return out


def review(
    *,
    records: Sequence[SealedRecord] | None = None,
    registry_path: Path | str | None = None,
    verdicts_path: Path | str | None = None,
    now: datetime | None = None,
    salience_lookup: SalienceLookup = default_salience_lookup,
    outcome_lookup: OutcomeLookup = default_outcome_lookup,
    dry_run: bool = False,
    rereview_closed: bool = False,
    root: Path | str | None = None,
) -> ReviewReport:
    """Run one review pass over every due entry.

    Parameters
    ----------
    records:
        Sealed records to review. Defaults to reading ``registry_path``. Passing
        them directly is how the dry run judges synthetic entries without any
        registry on disk.
    now:
        Injected clock. An entry is due when ``review_date <= now``.
    dry_run:
        Compute verdicts and write nothing. The returned records still carry
        chain fields — linked against the *current* tip — so a dry run shows
        exactly what would be appended.
    rereview_closed:
        By default an entry with a terminal verdict is skipped; ``PENDING``
        entries come back every pass. Set this to re-judge closed entries (a
        new record is appended; nothing is overwritten).
    """
    stamp = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    sealed = (
        list(records)
        if records is not None
        else load_sealed(registry_path or default_registry_path(root))
    )
    vpath = Path(verdicts_path) if verdicts_path else default_verdicts_path(root)

    previous = latest_verdicts(vpath)
    due = [r for r in sealed if r.is_due(stamp)]
    tip = read_tip(vpath)

    written: list[VerdictRecord] = []
    skipped = 0
    for record in due:
        prior = previous.get(record.entry_id)
        if (
            prior is not None
            and prior.get("verdict") in TERMINAL_VERDICTS
            and not rereview_closed
        ):
            skipped += 1
            continue
        payload = judge(
            record,
            now=stamp,
            salience_lookup=salience_lookup,
            outcome_lookup=outcome_lookup,
        )
        if dry_run:
            linked = link_record(payload, tip)
            tip = ChainTip(seq=linked["seq"], record_hash=linked["record_hash"])
        else:
            linked = append_record(vpath, payload)
        written.append(VerdictRecord.model_validate(linked))

    return ReviewReport(
        reviewed_at=stamp.isoformat(),
        dry_run=dry_run,
        due_count=len(due),
        skipped_closed=skipped,
        verdicts=written,
    )


def default_verdicts_path(root: Path | str | None = None) -> Path:
    """Default verdicts chain location."""
    from ..trunk import config as trunk_config

    base = Path(root) if root else trunk_config.project_root()
    return base / DEFAULT_VERDICTS_PATH


# --------------------------------------------------------------------------- #
# Synthetic entries — plan §8's "one dry-run review pass on synthetic entries"  #
# --------------------------------------------------------------------------- #


def synthetic_records(now: datetime | None = None) -> list[SealedRecord]:
    """Four sealed entries covering every verdict path, plus a not-due one.

    Deliberately hand-built rather than read from the real registry: the dry
    run must demonstrate the verdict logic on entries whose outcomes are known,
    which no real sealed entry can be.
    """
    stamp = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    past = date(stamp.year - 1, 1, 1).isoformat()
    future = date(stamp.year + 20, 1, 1).isoformat()

    def _mk(**kwargs: Any) -> SealedRecord:
        base: dict[str, Any] = {
            "entry_id": "synthetic",
            "kind": "prophecy",
            "sealed_at": stamp.isoformat(),
            "content_hash": "0" * 64,
            "status": "published",
            "armed_fraction": None,
            "publish_threshold": 0.8,
            "shape": "dated",
            "vault_rule": "not_applicable:dated",
            "text": "",
            "review_date": past,
            "seq": 0,
            "prev_hash": "0" * 64,
            "record_hash": "0" * 64,
        }
        base.update(kwargs)
        return SealedRecord.model_validate(base)

    return [
        _mk(
            seq=1,
            entry_id="synthetic:right",
            text="A prophecy whose criteria were met.",
            resolution_criteria=["the observable crossed the stated threshold"],
            tolerance_bands=[{"metric": "share", "relation": ">=", "value": 0.5}],
            window={
                "opening_signal": "the rupture signal fired",
                "counterfactual_discriminator": (
                    "compare against machines carrying the same variable on a "
                    "different trajectory"
                ),
                "closing_condition": "the trajectory re-normalizes to a plateau",
            },
            cited_card_ids=["machine:synthetic-a"],
        ),
        _mk(
            seq=2,
            entry_id="synthetic:wrong",
            text="A prophecy whose criteria were not met.",
            resolution_criteria=["the observable crossed the stated threshold"],
            tolerance_bands=[{"metric": "share", "relation": ">=", "value": 0.5}],
            window={
                "counterfactual_discriminator": "is the control group unchanged?",
            },
            cited_card_ids=["machine:synthetic-b", "machine:synthetic-c"],
            sidecar={"prime_movers": ["pm:synthetic"], "tensions": ["tension:synthetic"]},
        ),
        _mk(
            seq=3,
            entry_id="synthetic:irrelevant",
            text="A prophecy about a question nobody asks any more.",
            resolution_criteria=["the observable crossed the stated threshold"],
        ),
        _mk(
            seq=4,
            entry_id="synthetic:pending",
            text="A prophecy with no intake evidence yet.",
            resolution_criteria=["the observable crossed the stated threshold"],
        ),
        _mk(
            seq=5,
            entry_id="synthetic:not-due",
            review_date=future,
            text="A prophecy whose review date has not arrived.",
        ),
    ]


def synthetic_salience_lookup(record: SealedRecord) -> SalienceReading:
    """Stand-in WS2: only the entry named ``irrelevant`` has collapsed."""
    if record.entry_id.endswith(":irrelevant"):
        return SalienceReading(
            status="collapsed",
            concept="synthetic-concept",
            value=0.01,
            threshold=0.1,
            rationale=(
                "salience for the entry's concepts fell to 0.01, below the 0.1 "
                "collapse threshold: the question stopped mattering before it "
                "could be right or wrong"
            ),
            source="synthetic_salience_lookup",
        )
    return SalienceReading(status="alive", concept="synthetic-concept", value=0.6)


def synthetic_outcome_lookup(record: SealedRecord) -> Outcome | None:
    """Stand-in intake for the synthetic slate."""
    if record.entry_id.endswith(":right"):
        return Outcome(
            criteria_met=True,
            observed={"share": 0.61},
            evidence=[{"source": "synthetic", "note": "observed share 0.61 ≥ 0.50"}],
            discriminator_answer="the control group did not move",
            discriminator_answer_state=DISC_SUPPORTS_CAUSAL,
        )
    if record.entry_id.endswith(":wrong"):
        return Outcome(
            criteria_met=False,
            observed={"share": 0.12},
            evidence=[{"source": "synthetic", "note": "observed share 0.12 < 0.50"}],
            what_diverged=(
                "the prime mover saturated two decades earlier than the sealed "
                "trajectory class implied"
            ),
            implicated_card_ids=["machine:synthetic-b"],
            implicated_claims=["claim:synthetic-1"],
        )
    if record.entry_id.endswith(":irrelevant"):
        return Outcome(criteria_met=True, observed={"share": 0.9})
    return None


# --------------------------------------------------------------------------- #
# CLI                                                                          #
# --------------------------------------------------------------------------- #


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m prime_radiant.divergence.review",
        description=(
            "Run the Divergence Ledger's periodic review pass (WS3, plan §8). "
            "Verdicts: RIGHT | WRONG | RENDERED_IRRELEVANT | PENDING."
        ),
    )
    parser.add_argument("--registry", help="registry.jsonl to review")
    parser.add_argument("--verdicts", help="verdicts.jsonl to append to")
    parser.add_argument("--now", help="ISO timestamp to use as review time")
    parser.add_argument(
        "--dry-run", action="store_true", help="compute verdicts; write nothing"
    )
    parser.add_argument(
        "--synthetic",
        action="store_true",
        help="review synthetic entries instead of the registry (implies --dry-run)",
    )
    parser.add_argument(
        "--rereview-closed",
        action="store_true",
        help="re-judge entries that already have a terminal verdict",
    )
    parser.add_argument(
        "--verify", action="store_true", help="verify the verdicts hash chain and exit"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    vpath = Path(args.verdicts) if args.verdicts else default_verdicts_path()

    if args.verify:
        report: ChainReport = verify_chain(vpath)
        if report.ok:
            print(f"OK  {report.count} verdict(s), chain intact: {report.path}")
            return 0
        print(
            f"BROKEN  {report.path}:{report.first_bad_line}: {report.reason}",
            file=sys.stderr,
        )
        return 1

    now = datetime.fromisoformat(args.now) if args.now else datetime.now(timezone.utc)
    if args.synthetic:
        result = review(
            records=synthetic_records(now),
            verdicts_path=vpath,
            now=now,
            salience_lookup=synthetic_salience_lookup,
            outcome_lookup=synthetic_outcome_lookup,
            dry_run=True,
        )
    else:
        result = review(
            registry_path=Path(args.registry) if args.registry else None,
            verdicts_path=vpath,
            now=now,
            dry_run=args.dry_run,
            rereview_closed=args.rereview_closed,
        )

    for record in result.verdicts:
        print(json.dumps(record.model_dump(), ensure_ascii=False, default=str))

    summary = ", ".join(f"{k}={v}" for k, v in sorted(result.counts.items())) or "none"
    tail = " (dry run — nothing written)" if result.dry_run else f" → {vpath}"
    print(
        f"\n{result.due_count} due, {len(result.verdicts)} judged "
        f"({summary}), {result.skipped_closed} already closed{tail}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entrypoint
    raise SystemExit(main())


__all__ = [
    "CAVEAT_CRITERIA_UNDETERMINED",
    "CAVEAT_DISCRIMINATOR_UNANSWERED",
    "CAVEAT_NO_DISCRIMINATOR",
    "CAVEAT_NO_INTAKE",
    "CAVEAT_SALIENCE_UNAVAILABLE",
    "CAVEAT_VAULTED_AT_SEAL",
    "DISC_INCONCLUSIVE",
    "DISC_SUPPORTS_CAUSAL",
    "DISC_UNANSWERED",
    "DISC_WOULD_HAVE_ANYWAY",
    "PENDING",
    "RENDERED_IRRELEVANT",
    "RIGHT",
    "TERMINAL_VERDICTS",
    "WRONG",
    "Outcome",
    "ReviewReport",
    "SalienceReading",
    "VerdictRecord",
    "default_outcome_lookup",
    "default_salience_lookup",
    "default_verdicts_path",
    "judge",
    "latest_verdicts",
    "main",
    "review",
    "synthetic_outcome_lookup",
    "synthetic_records",
    "synthetic_salience_lookup",
]
