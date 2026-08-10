"""Sealing head outputs into the Divergence Ledger (WS3 register half).

Plan §8: *seal any head output — content hash, timestamp, corpus manifest hash,
tolerance bands, resolution criteria, review date. Append-only
``data/ledger/registry.jsonl``, committed to git.*

Sealing is the act that makes an output falsifiable. Before it, a prophecy is
prose; after it, there is a timestamped record of exactly what was claimed,
against which corpus, and by what date it will be judged — and the record
cannot be quietly improved later (see :mod:`.chain`).

The vault rule (§15.2)
----------------------
Conditional prophecies carry a **trigger set** over state variables / rupture
signals and an **armed fraction** — how many trigger conditions already hold.
Venkatesh's vault: *"if these 100 variables reach a state, and 80 are already in
place, open the vault and make the prophecy."* An entry whose armed fraction is
below :data:`DEFAULT_PUBLISH_THRESHOLD` is sealed ``vaulted``; at or above, it is
sealed ``published``.

Both are sealed. The vault is a **visibility state, not a gate on sealing** —
withholding the seal until a prophecy looked good would destroy the ledger's
whole purpose, and §15.4 forbids burying anything.

Dated entries
-------------
§15.2 keeps dated bands legal "where the register demands them (Seldon)", and
the DM→LM holdout items P1–P5 are dated predictions, not conditional ones. For
those the vault rule has no input: an empty trigger set would make the armed
fraction ``0.0`` by arithmetic accident and vault every dated prediction, which
contradicts §8's instruction to register P1–P5 immediately. So an entry has a
:attr:`LedgerEntry.shape`:

- ``conditional`` (default when trigger conditions are present) — vault rule
  applies; the armed fraction decides.
- ``dated`` (default when there are none) — vault rule is not applicable, the
  entry publishes on its review date alone, and ``armed_fraction`` is ``None``
  rather than a misleading zero.

Declaring ``shape="conditional"`` with an empty trigger set is allowed and
vaults the entry: a conditional prophecy that names no conditions is exactly
the vague hedge §15.3 rules out.

Future-slate fields
-------------------
:class:`LedgerEntry` and :class:`SealedRecord` carry an additive block —
``label``, ``domain``, ``formed_on``, ``triggers``, ``claim``, ``discriminator``,
``target_card_id``, ``mode``, ``successor_hint`` — used by the ``emergence`` and
``termination`` kinds and left null by every other kind. They are columns rather
than ``sidecar`` keys because the Atlas exporter reads ``registry.jsonl``
directly to render the future region of the map (§18.3). :mod:`.future` builds
them.
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from datetime import date, datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any, Iterable, Literal, Mapping, Sequence

from pydantic import BaseModel, Field, field_validator

from . import chain
from .chain import ChainReport, append_record, content_hash, load_records, verify_chain

if TYPE_CHECKING:  # pragma: no cover - typing only
    from ..trunk.api import HeadResult

#: Fraction of a conditional entry's trigger set that must already hold before
#: it is *published* rather than *vaulted* (§15.2).
#:
#: 0.8 is the plan's strawman — Venkatesh's "80 of 100 variables". It is
#: **open question 5** (plan §14.6), user-owned and not yet decided, which is
#: why it lives here as one named constant: changing the policy is a one-line
#: edit plus a re-run of :func:`restatus`, never a hunt through call sites.
DEFAULT_PUBLISH_THRESHOLD = 0.8

STATUS_PUBLISHED = "published"
STATUS_VAULTED = "vaulted"

#: Why the vault rule did or did not fire — recorded so a reader never has to
#: re-derive the policy from the numbers.
VAULT_APPLIED = "applied"
VAULT_NOT_APPLICABLE_DATED = "not_applicable:dated"

#: Default ledger location (plan §8). Data, not a derived artifact: committed.
DEFAULT_REGISTRY_PATH = Path("data/ledger/registry.jsonl")

Shape = Literal["conditional", "dated"]


class RegisterError(RuntimeError):
    """Raised when an entry cannot be sealed."""


class AlreadySealedError(RegisterError):
    """The registry already holds this entry id or this exact content."""


def _iso_date(value: str | date | datetime) -> str:
    """Normalize a review date to ``YYYY-MM-DD``."""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    text = str(value).strip()
    try:
        return date.fromisoformat(text[:10]).isoformat()
    except ValueError as exc:
        raise RegisterError(
            f"review_date must be an ISO date (YYYY-MM-DD), got {value!r}"
        ) from exc


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


# Both models below carry a field literally named ``register``. Pydantic's
# metaclass inherits ``ABCMeta.register``, so that name trips a UserWarning
# about shadowing a parent attribute. The shadowing is harmless — an instance
# field over a classmethod reachable only through the class — and ``register``
# is both the plan's word for the prophecy register (decision G) and the JSON
# key the ledger format needs; renaming it would wedge a translation layer
# between the docs and the data. The one specific warning is suppressed across
# these two class definitions only, and global warning state is restored right
# after them.
_shadow_warning_ctx = warnings.catch_warnings()
_shadow_warning_ctx.__enter__()
warnings.filterwarnings(
    "ignore",
    message=r'Field name "register".*shadows an attribute in parent',
    category=UserWarning,
)


class LedgerEntry(BaseModel):
    """What a caller hands to :func:`seal` — one registrable claim.

    Deliberately not a head-specific type: predictions, prophecies, story
    claims and hand-written holdout items all seal through this one shape, so
    the ledger stays one chain rather than four.
    """

    entry_id: str
    text: str
    kind: str = "prophecy"

    # --- what produced it -------------------------------------------------- #
    head: str | None = None
    register: str | None = None
    #: WS7 ontological path grammar (§16.2) — "which ontology produced this
    #: worldview" is part of the claim, so it is sealed with it.
    grammar_id: str | None = None
    #: §18.2 — the Atlas deep link showing *how* this was arrived at, as a
    #: highlighted constellation at the relevant year. Sealed as a first-class
    #: field rather than left inside ``sidecar`` so a reader of the registry
    #: alone can open the map without parsing a nested blob.
    atlas_view: str | None = None
    corpus_manifest_hash: str | None = None
    sidecar: dict[str, Any] = Field(default_factory=dict)

    # --- what it claims ---------------------------------------------------- #
    shape: Shape | None = None
    trigger_conditions: list[dict[str, Any]] = Field(default_factory=list)
    #: Explicit override for the armed fraction. Left ``None``, it is counted
    #: from ``trigger_conditions[*].currently_armed``.
    armed_fraction: float | None = None
    tolerance_bands: list[dict[str, Any]] = Field(default_factory=list)
    resolution_criteria: list[str] = Field(default_factory=list)
    window: dict[str, Any] | None = None
    probability: float | None = None
    horizon_year: int | None = None

    # --- future-slate shape (kind=emergence | termination) ------------------ #
    # Additive: every field defaults to empty, so a prediction/prophecy/story
    # entry seals byte-identically apart from the new null columns. See
    # :mod:`.future` for the contract these carry and why they are top-level
    # rather than buried in ``sidecar`` — the Atlas exporter reads
    # ``registry.jsonl`` directly and must not have to parse a nested blob.
    label: str | None = None
    domain: str | None = None
    formed_on: list[str] = Field(default_factory=list)
    triggers: list[dict[str, Any]] = Field(default_factory=list)
    claim: str | None = None
    discriminator: str | None = None
    target_card_id: str | None = None
    mode: str | None = None
    successor_hint: str | None = None

    # --- how it will be judged --------------------------------------------- #
    review_date: str

    # --- provenance -------------------------------------------------------- #
    cited_card_ids: list[str] = Field(default_factory=list)
    source: dict[str, Any] = Field(default_factory=dict)
    supersedes: str | None = None
    notes: str | None = None

    @field_validator("review_date", mode="before")
    @classmethod
    def _normalize_review_date(cls, value: Any) -> str:
        return _iso_date(value)

    @field_validator("armed_fraction")
    @classmethod
    def _check_fraction(cls, value: float | None) -> float | None:
        if value is not None and not 0.0 <= value <= 1.0:
            raise ValueError(f"armed_fraction must be in [0, 1], got {value}")
        return value

    @field_validator("resolution_criteria", mode="before")
    @classmethod
    def _listify(cls, value: Any) -> Any:
        return [value] if isinstance(value, str) else value

    def effective_shape(self) -> Shape:
        """Declared shape, else inferred from the presence of triggers."""
        if self.shape is not None:
            return self.shape
        return "conditional" if self.trigger_conditions else "dated"


class SealedRecord(BaseModel):
    """One line of ``registry.jsonl``, as written."""

    # --- chain ------------------------------------------------------------- #
    seq: int
    prev_hash: str
    record_hash: str

    # --- identity ---------------------------------------------------------- #
    entry_id: str
    kind: str
    sealed_at: str
    content_hash: str

    # --- vault rule (§15.2) ------------------------------------------------- #
    status: str
    armed_fraction: float | None
    publish_threshold: float
    shape: str
    vault_rule: str

    # --- provenance -------------------------------------------------------- #
    head: str | None = None
    register: str | None = None
    grammar_id: str | None = None
    atlas_view: str | None = None
    corpus_manifest_hash: str | None = None

    # --- the claim ---------------------------------------------------------- #
    text: str
    trigger_conditions: list[dict[str, Any]] = Field(default_factory=list)
    tolerance_bands: list[dict[str, Any]] = Field(default_factory=list)
    resolution_criteria: list[str] = Field(default_factory=list)
    window: dict[str, Any] | None = None
    probability: float | None = None
    horizon_year: int | None = None
    review_date: str

    # --- future-slate shape (see LedgerEntry above, and :mod:`.future`) ------ #
    label: str | None = None
    domain: str | None = None
    formed_on: list[str] = Field(default_factory=list)
    triggers: list[dict[str, Any]] = Field(default_factory=list)
    claim: str | None = None
    discriminator: str | None = None
    target_card_id: str | None = None
    mode: str | None = None
    successor_hint: str | None = None

    cited_card_ids: list[str] = Field(default_factory=list)
    sidecar: dict[str, Any] = Field(default_factory=dict)
    source: dict[str, Any] = Field(default_factory=dict)
    supersedes: str | None = None
    notes: str | None = None

    @property
    def published(self) -> bool:
        return self.status == STATUS_PUBLISHED

    def is_due(self, now: datetime | date) -> bool:
        """Is this entry's review date reached?"""
        today = now.date() if isinstance(now, datetime) else now
        return date.fromisoformat(self.review_date) <= today


# End of the ``register``-field shadow suppression opened above.
_shadow_warning_ctx.__exit__(None, None, None)


def compute_armed_fraction(
    triggers: Sequence[Mapping[str, Any]], *, override: float | None = None
) -> float | None:
    """Fraction of trigger conditions currently holding.

    ``currently_armed`` is tri-state in WS1's briefs: ``True``, ``False``, or
    ``None`` for "not yet observable" (nothing wires it until WS2 salience and
    the WS3 intake updater land). Unknown counts as not-armed, so the fraction
    is a floor rather than a guess — the vault errs toward withholding.
    """
    if override is not None:
        return float(override)
    if not triggers:
        return None
    armed = sum(1 for t in triggers if t.get("currently_armed") is True)
    return round(armed / len(triggers), 4)


def apply_vault_rule(
    shape: Shape,
    armed_fraction: float | None,
    publish_threshold: float,
) -> tuple[str, str]:
    """The §15.2 decision. Returns ``(status, vault_rule)``."""
    if shape == "dated":
        return STATUS_PUBLISHED, VAULT_NOT_APPLICABLE_DATED
    fraction = armed_fraction if armed_fraction is not None else 0.0
    status = STATUS_PUBLISHED if fraction >= publish_threshold else STATUS_VAULTED
    return status, VAULT_APPLIED


def build_record_payload(
    entry: LedgerEntry,
    *,
    now: datetime | None = None,
    publish_threshold: float = DEFAULT_PUBLISH_THRESHOLD,
) -> dict[str, Any]:
    """Everything a sealed record says, before it is linked onto the chain.

    Pure and clock-injectable: same entry + same ``now`` → byte-identical
    payload, which is what lets the tests assert on hashes.
    """
    stamp = (now or _utcnow()).astimezone(timezone.utc)
    shape = entry.effective_shape()
    armed = (
        compute_armed_fraction(entry.trigger_conditions, override=entry.armed_fraction)
        if shape == "conditional"
        else entry.armed_fraction
    )
    status, vault_rule = apply_vault_rule(shape, armed, publish_threshold)

    return {
        "entry_id": entry.entry_id,
        "kind": entry.kind,
        "sealed_at": stamp.isoformat(),
        # The hash covers text + sidecar: the prose *and* the structured claim
        # beside it. Changing either after sealing is a different prophecy.
        "content_hash": content_hash({"text": entry.text, "sidecar": entry.sidecar}),
        "status": status,
        "armed_fraction": armed,
        "publish_threshold": publish_threshold,
        "shape": shape,
        "vault_rule": vault_rule,
        "head": entry.head,
        "register": entry.register,
        "grammar_id": entry.grammar_id,
        "atlas_view": entry.atlas_view,
        "corpus_manifest_hash": entry.corpus_manifest_hash,
        "text": entry.text,
        "trigger_conditions": entry.trigger_conditions,
        "tolerance_bands": entry.tolerance_bands,
        "resolution_criteria": entry.resolution_criteria,
        "window": entry.window,
        "probability": entry.probability,
        "horizon_year": entry.horizon_year,
        "review_date": entry.review_date,
        "label": entry.label,
        "domain": entry.domain,
        "formed_on": entry.formed_on,
        "triggers": entry.triggers,
        "claim": entry.claim,
        "discriminator": entry.discriminator,
        "target_card_id": entry.target_card_id,
        "mode": entry.mode,
        "successor_hint": entry.successor_hint,
        "cited_card_ids": entry.cited_card_ids,
        "sidecar": entry.sidecar,
        "source": entry.source,
        "supersedes": entry.supersedes,
        "notes": entry.notes,
    }


def default_registry_path(root: Path | str | None = None) -> Path:
    """Default registry location, resolved against the project root.

    Named ``default_…`` because ``seal``'s keyword argument is
    ``registry_path`` (plan §8's wording) and a same-named module function
    would be shadowed inside it.
    """
    from ..trunk import config as trunk_config

    base = Path(root) if root else trunk_config.project_root()
    return base / DEFAULT_REGISTRY_PATH


def seal(
    entry: LedgerEntry | Mapping[str, Any],
    *,
    registry_path: Path | str | None = None,
    now: datetime | None = None,
    publish_threshold: float = DEFAULT_PUBLISH_THRESHOLD,
    allow_duplicate: bool = False,
    root: Path | str | None = None,
) -> SealedRecord:
    """Seal one entry into the append-only registry.

    Parameters
    ----------
    entry:
        A :class:`LedgerEntry` or a mapping coercible to one.
    registry_path:
        Chain file. Defaults to ``<root>/data/ledger/registry.jsonl``.
    now:
        Injected clock (UTC). Defaults to wall-clock now.
    publish_threshold:
        The §15.2 armed-fraction threshold. See
        :data:`DEFAULT_PUBLISH_THRESHOLD`.
    allow_duplicate:
        By default re-sealing a known ``entry_id`` or an identical
        ``content_hash`` raises :class:`AlreadySealedError`, so the seeding
        commands are safe to re-run. A genuine revision should be a *new*
        entry id carrying ``supersedes``, never an overwrite.
    """
    model = entry if isinstance(entry, LedgerEntry) else LedgerEntry.model_validate(entry)
    path = Path(registry_path) if registry_path else default_registry_path(root)

    payload = build_record_payload(model, now=now, publish_threshold=publish_threshold)

    if not allow_duplicate:
        for existing in load_records(path):
            if existing.get("entry_id") == model.entry_id:
                raise AlreadySealedError(
                    f"entry_id {model.entry_id!r} is already sealed at seq "
                    f"{existing.get('seq')}; seal a new id with "
                    "supersedes=<old id> to revise it"
                )
            if existing.get("content_hash") == payload["content_hash"]:
                raise AlreadySealedError(
                    f"identical content is already sealed as "
                    f"{existing.get('entry_id')!r} at seq {existing.get('seq')}"
                )

    return SealedRecord.model_validate(append_record(path, payload))


def load_sealed(
    registry_path: Path | str | None = None, *, root: Path | str | None = None
) -> list[SealedRecord]:
    """Every sealed record, in chain order."""
    path = Path(registry_path) if registry_path else default_registry_path(root)
    return [SealedRecord.model_validate(r) for r in load_records(path)]


def due_entries(
    records: Iterable[SealedRecord], now: datetime | date
) -> list[SealedRecord]:
    """Records whose review date has arrived."""
    return [r for r in records if r.is_due(now)]


# --------------------------------------------------------------------------- #
# HeadResult / trace adapters                                                  #
# --------------------------------------------------------------------------- #


def _tolerance_bands(value: Any) -> list[dict[str, Any]]:
    """Coerce a head's tolerance bands into the ledger's list-of-records shape.

    The prophecy composer's spec asks for one prose statement ("within two
    decades either way"); the prediction head produces structured bands. Both
    seal into the same field, so a bare string becomes one record rather than
    a validation error — or, worse, a list of its own characters.
    """
    if value is None or value == "":
        return []
    if isinstance(value, Mapping):
        return [dict(value)]
    if isinstance(value, str):
        return [{"statement": value}]
    out: list[dict[str, Any]] = []
    for item in value:
        out.append(dict(item) if isinstance(item, Mapping) else {"statement": str(item)})
    return out


def _sidecar_grammar_id(sidecar: Mapping[str, Any]) -> str | None:
    path = sidecar.get("ontological_path")
    if isinstance(path, Mapping):
        value = path.get("grammar_id") or path.get("grammar")
        return str(value) if value else None
    return str(path) if isinstance(path, str) and path else None


def from_head_result(
    result: "HeadResult" | Any,
    *,
    entry_id: str,
    review_date: str | date | datetime,
    kind: str = "prophecy",
    **overrides: Any,
) -> LedgerEntry:
    """Build an entry from a :class:`~prime_radiant.trunk.api.HeadResult`.

    Duck-typed on purpose (``getattr``): the trunk is not imported at runtime,
    so a head living outside :mod:`prime_radiant.trunk` can seal through the
    same door. Trigger set, armed fraction, tolerance bands and the §15.1
    window come from the sidecar — the prophecy head's structured half — and
    are absent for heads that do not produce them.
    """
    sidecar = dict(getattr(result, "sidecar", None) or {})
    triggers = list(sidecar.get("trigger_conditions") or [])
    fields: dict[str, Any] = {
        "entry_id": entry_id,
        "kind": kind,
        "text": getattr(result, "text", "") or "",
        "head": getattr(result, "head", None),
        "register": sidecar.get("register") or getattr(result, "register", None),
        "grammar_id": _sidecar_grammar_id(sidecar),
        # §18.2: every sealed entry gains the Atlas view it was arrived at from.
        "atlas_view": sidecar.get("atlas_view"),
        "corpus_manifest_hash": getattr(result, "corpus_manifest_hash", None),
        "sidecar": sidecar,
        "trigger_conditions": triggers,
        "armed_fraction": sidecar.get("armed_fraction"),
        "tolerance_bands": _tolerance_bands(sidecar.get("tolerance_bands")),
        "resolution_criteria": list(sidecar.get("resolution_criteria") or []),
        "window": sidecar.get("window"),
        "probability": sidecar.get("probability"),
        "horizon_year": sidecar.get("horizon_year"),
        "review_date": review_date,
        "cited_card_ids": list(getattr(result, "cited_card_ids", None) or []),
        "source": {
            "trace_id": getattr(result, "trace_id", None),
            "trace_path": getattr(result, "trace_path", None),
            "provider": getattr(result, "provider", None),
            "model": getattr(result, "model", None),
            "context_assembler": getattr(result, "context_assembler", None),
        },
    }
    fields.update(overrides)
    return LedgerEntry.model_validate(fields)


class _TraceView:
    """Minimal HeadResult-shaped view over a trace JSONL file."""

    def __init__(self, meta: Mapping[str, Any], final: Mapping[str, Any]) -> None:
        self.head = meta.get("head")
        self.text = str(final.get("text") or "")
        self.cited_card_ids = list(final.get("cited_card_ids") or [])
        self.corpus_manifest_hash = meta.get("corpus_manifest_hash")
        self.trace_id = meta.get("trace_id")
        self.provider = meta.get("provider")
        self.model = meta.get("model")
        self.context_assembler = meta.get("context_assembler")
        # The ``final`` line carries the full sidecar (trunk.api writes it
        # there so §17's disclosure levels render from the trace alone); the
        # ``meta`` line historically carried only its key names. Prefer the
        # real one, keep the old location as a fallback for older traces.
        self.sidecar: dict[str, Any] = dict(
            final.get("sidecar") or meta.get("sidecar") or {}
        )
        self.register = self.sidecar.get("register")
        self.trace_path: str | None = None


def entry_from_trace(
    trace_path: Path | str,
    *,
    entry_id: str,
    review_date: str | date | datetime,
    kind: str = "prophecy",
    **overrides: Any,
) -> LedgerEntry:
    """Read a trunk trace JSONL and build a sealable entry from it.

    The trace's ``meta`` line carries head/provider/model/corpus manifest; the
    ``final`` line carries the answer text, the ids it actually cited and the
    run's full sidecar. A prophecy trace therefore seals with its trigger set,
    window and ``atlas_view`` already attached; for traces from heads that
    produce none (or from older runs that did not embed the sidecar), those
    fields must be supplied as overrides — which is honest: they are claims
    about the future, not run metadata.
    """
    path = Path(trace_path)
    if not path.is_file():
        raise RegisterError(f"trace not found: {path}")
    meta: dict[str, Any] = {}
    final: dict[str, Any] = {}
    for _lineno, text in chain.iter_lines(path):
        try:
            row = json.loads(text)
        except json.JSONDecodeError as exc:
            raise RegisterError(f"{path}: malformed trace line ({exc})") from exc
        if not isinstance(row, dict):
            continue
        if row.get("record") == "meta":
            meta = row
        elif row.get("record") == "final":
            final = row
    if not meta or not final:
        raise RegisterError(
            f"{path}: trace is missing a 'meta' and/or 'final' record — "
            "it is not a completed trunk run"
        )
    overrides.setdefault("source", {})
    view = _TraceView(meta, final)
    view.trace_path = str(path)
    entry = from_head_result(
        view, entry_id=entry_id, review_date=review_date, kind=kind
    )
    source = {**entry.source, "trace_path": str(path), **(overrides.pop("source") or {})}
    return entry.model_copy(update={"source": source, **overrides})


# --------------------------------------------------------------------------- #
# CLI                                                                          #
# --------------------------------------------------------------------------- #


def _json_arg(text: str, flag: str) -> Any:
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise RegisterError(f"{flag}: not valid JSON ({exc})") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m prime_radiant.divergence.register",
        description=(
            "Seal a head output into the Divergence Ledger (WS3, plan §8). "
            "Append-only: sealing never rewrites a prior line."
        ),
    )
    parser.add_argument(
        "--trace", help="trunk trace JSONL to seal (from `python -m prime_radiant ask`)"
    )
    parser.add_argument("--entry-id", help="stable id for this registry entry")
    parser.add_argument(
        "--review-date", help="ISO date (YYYY-MM-DD) when this entry comes up for review"
    )
    parser.add_argument("--kind", default="prophecy", help="prophecy | prediction | story")
    parser.add_argument("--register", help="prophecy register (Seldon, Delphic, …)")
    parser.add_argument("--grammar-id", help="WS7 ontological path grammar id (§16.2)")
    parser.add_argument(
        "--shape",
        choices=["conditional", "dated"],
        help="override the vault-rule shape (default: inferred from --triggers)",
    )
    parser.add_argument(
        "--triggers", help="JSON list of trigger conditions (§15.2 trigger set)"
    )
    parser.add_argument("--window", help="JSON §15.1 window block")
    parser.add_argument(
        "--tolerance-bands", help="JSON list of tolerance bands"
    )
    parser.add_argument(
        "--criterion",
        action="append",
        default=[],
        dest="criteria",
        help="resolution criterion (repeatable)",
    )
    parser.add_argument("--probability", type=float, help="stated probability, if any")
    parser.add_argument("--horizon-year", type=int, help="horizon year, if any")
    parser.add_argument("--notes")
    parser.add_argument("--supersedes", help="entry id this one revises")
    parser.add_argument(
        "--registry", help=f"registry path (default: {DEFAULT_REGISTRY_PATH})"
    )
    parser.add_argument(
        "--publish-threshold",
        type=float,
        default=DEFAULT_PUBLISH_THRESHOLD,
        help=(
            "armed-fraction threshold for publication vs vault "
            f"(default {DEFAULT_PUBLISH_THRESHOLD}; plan open question 5)"
        ),
    )
    parser.add_argument(
        "--now", help="ISO timestamp to use as the seal time (default: now, UTC)"
    )
    parser.add_argument(
        "--allow-duplicate",
        action="store_true",
        help="permit re-sealing an id/content already in the registry",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the record that would be sealed; write nothing",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="verify the registry hash chain and exit",
    )
    parser.add_argument(
        "--list", action="store_true", help="list sealed entries and exit"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    path = Path(args.registry) if args.registry else default_registry_path()

    if args.verify:
        report: ChainReport = verify_chain(path)
        if report.ok:
            print(f"OK  {report.count} sealed record(s), chain intact: {report.path}")
            return 0
        print(
            f"BROKEN  {report.path}:{report.first_bad_line}: {report.reason}",
            file=sys.stderr,
        )
        return 1

    if args.list:
        for record in load_sealed(path):
            print(
                f"{record.seq:>4}  {record.status:<9}  {record.review_date}  "
                f"{record.entry_id}  ({record.kind}"
                + (f"/{record.register}" if record.register else "")
                + ")"
            )
        return 0

    if not args.trace:
        parser.error("--trace is required (or use --verify / --list)")
    if not args.entry_id:
        parser.error("--entry-id is required")
    if not args.review_date:
        parser.error("--review-date is required — an entry with no review date "
                     "can never be judged, which defeats the ledger")

    overrides: dict[str, Any] = {"resolution_criteria": list(args.criteria)}
    if args.triggers:
        overrides["trigger_conditions"] = _json_arg(args.triggers, "--triggers")
    if args.window:
        overrides["window"] = _json_arg(args.window, "--window")
    if args.tolerance_bands:
        overrides["tolerance_bands"] = _json_arg(args.tolerance_bands, "--tolerance-bands")
    for key in ("register", "grammar_id", "shape", "probability", "horizon_year", "notes", "supersedes"):
        value = getattr(args, key, None)
        if value is not None:
            overrides[key] = value

    entry = entry_from_trace(
        args.trace,
        entry_id=args.entry_id,
        review_date=args.review_date,
        kind=args.kind,
        **overrides,
    )
    now = datetime.fromisoformat(args.now) if args.now else None

    if args.dry_run:
        payload = build_record_payload(
            entry, now=now, publish_threshold=args.publish_threshold
        )
        print(json.dumps(payload, indent=2, ensure_ascii=False, default=str))
        print("\n(dry run — nothing written)", file=sys.stderr)
        return 0

    try:
        record = seal(
            entry,
            registry_path=path,
            now=now,
            publish_threshold=args.publish_threshold,
            allow_duplicate=args.allow_duplicate,
        )
    except AlreadySealedError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    print(
        f"sealed seq={record.seq} {record.entry_id} status={record.status} "
        f"review={record.review_date} content_hash={record.content_hash[:12]}… → {path}"
    )
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entrypoint
    raise SystemExit(main())


__all__ = [
    "DEFAULT_PUBLISH_THRESHOLD",
    "DEFAULT_REGISTRY_PATH",
    "STATUS_PUBLISHED",
    "STATUS_VAULTED",
    "VAULT_APPLIED",
    "VAULT_NOT_APPLICABLE_DATED",
    "AlreadySealedError",
    "LedgerEntry",
    "RegisterError",
    "SealedRecord",
    "apply_vault_rule",
    "build_record_payload",
    "compute_armed_fraction",
    "default_registry_path",
    "due_entries",
    "entry_from_trace",
    "from_head_result",
    "load_sealed",
    "main",
    "seal",
]
