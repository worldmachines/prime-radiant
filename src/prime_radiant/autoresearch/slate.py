"""Holdout selection, question derivation, and slate assembly.

Three steps, all deterministic:

1. **Split the corpus at the pivot year.** Cards active at the pivot are the
   *visible* world; cards that start after it (and before the target year)
   are the *record* — what actually emerged. The head only ever sees the
   first through the trunk's own ``pivot_year`` handling; the second exists
   so the judge can grade a hindcast against the target year rather than
   against its own priors.

2. **Derive questions from the corpus.** The canonical first slate is the
   1963 → 2026 anti-Jetsons hindcast (plan §10): pick subjects that were
   load-bearing *at the pivot*, and ask what becomes of them. Subject choice
   is ranked, not sampled — same corpus, same questions, forever.

3. **Cross questions with arms.** An arm is ``{head, register, grammar}``.
   The cross product is the slate. Nothing here checks whether a head is
   built or whether there is budget: the slate is the experimental design,
   and the runner reports what it could afford of it.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping, Sequence

from .cells import TournamentCell, stable_hash

#: Question template for a hindcast cell. ``{subject}`` is a card's name.
DEFAULT_QUESTION_TEMPLATE = (
    "Standing in {pivot_year}, what becomes of {subject} by {target_year}? "
    "Name the machines that succeed or absorb it, the tensions that carry it "
    "there, and what the {target_year} world will and will not care about in "
    "it."
)

#: Question template when there is no target year to reason toward.
DEFAULT_OPEN_TEMPLATE = (
    "What is loading under {subject}, and what does that pressure become?"
)

#: Cards below this currency index are poor hindcast subjects — a machine that
#: was already spent at the pivot has no trajectory left to ask about.
DEFAULT_MIN_SUBJECT_CURRENCY = 0.0


def _as_rows(cards: Any) -> list[dict[str, Any]]:
    """Accept the DuckDB dataset's ``list[dict]`` or a DataFrame-alike."""
    if cards is None:
        return []
    if isinstance(cards, list):
        return [dict(row) for row in cards if isinstance(row, Mapping)]
    to_dict = getattr(cards, "to_dict", None)
    if callable(to_dict):  # pandas DataFrame
        return [dict(row) for row in to_dict(orient="records")]
    return [dict(row) for row in cards if isinstance(row, Mapping)]


def _int_or_none(value: Any) -> int | None:
    try:
        if value is None:
            return None
        return int(value)
    except (TypeError, ValueError):
        return None


def _float_or(value: Any, default: float) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _era(row: Mapping[str, Any]) -> str:
    return str(row.get("parent_machine") or "").strip().upper()


def split_at_pivot(
    cards: Any,
    pivot_year: int,
    *,
    target_year: int | None = None,
    eras: Sequence[str] = ("DM", "LM"),
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """``(visible_at_pivot, emerged_after_pivot)``.

    A card is *visible at the pivot* when it had started by then and had not
    already ended. A card is *in the record* when it starts strictly after the
    pivot, at or before the target year, and belongs to one of ``eras``.

    Cards with no ``t_active_start`` are dropped from both sides: an undated
    card can neither be shown as visible nor scored as emergent.
    """
    allowed = {e.strip().upper() for e in eras if str(e).strip()}
    visible: list[dict[str, Any]] = []
    emerged: list[dict[str, Any]] = []

    for row in _as_rows(cards):
        start = _int_or_none(row.get("t_active_start"))
        if start is None:
            continue
        end = _int_or_none(row.get("t_active_end"))
        if start <= pivot_year and (end is None or end > pivot_year):
            visible.append(row)
        elif start > pivot_year:
            if target_year is not None and start > target_year:
                continue
            if allowed and _era(row) not in allowed:
                continue
            emerged.append(row)

    visible.sort(key=lambda r: str(r.get("id") or ""))
    emerged.sort(key=lambda r: str(r.get("id") or ""))
    return visible, emerged


#: Characters of a card's description kept in the projected split. A holdout
#: artefact is a digest, not a card dump: the judge is shown a shorter slice
#: still, and anything longer belongs behind ``fetch_card_payload``.
DESCRIPTION_CHARS = 400


def project(rows: Iterable[Mapping[str, Any]], *, max_rows: int | None = None) -> list[dict[str, Any]]:
    """Slim a card row down to what the harness and the judge actually need.

    The full row carries ``payload`` (the whole card, thousands of chars) and
    embedding columns. Neither belongs in a persisted holdout artefact, and
    the judge is better served by a one-line digest than by a wall of YAML.
    """
    out: list[dict[str, Any]] = []
    for row in rows:
        out.append(
            {
                "id": row.get("id"),
                "name": row.get("name"),
                "era": _era(row) or None,
                "phase": row.get("phase_in_parent"),
                "t_active_start": _int_or_none(row.get("t_active_start")),
                "t_active_end": _int_or_none(row.get("t_active_end")),
                "currency_index": _float_or(row.get("currency_index"), 0.0),
                "description": (
                    str(row.get("description") or "").strip()[:DESCRIPTION_CHARS] or None
                ),
            }
        )
        if max_rows is not None and len(out) >= max_rows:
            break
    return out


def rank_subjects(
    visible: Sequence[Mapping[str, Any]],
    *,
    limit: int,
    min_currency: float = DEFAULT_MIN_SUBJECT_CURRENCY,
    eras: Sequence[str] = (),
) -> list[dict[str, Any]]:
    """Pick hindcast subjects: most-current first, ties broken on card id.

    Currency index is the corpus's own answer to "how live was this machine",
    so ranking by it picks subjects a well-informed observer standing at the
    pivot would actually have been looking at — which is the whole point of a
    hindcast. Ranking (never sampling) keeps the slate reproducible.
    """
    allowed = {e.strip().upper() for e in eras if str(e).strip()}
    pool = [
        row
        for row in visible
        if _float_or(row.get("currency_index"), 0.0) >= min_currency
        and (not allowed or _era(row) in allowed)
        and str(row.get("name") or "").strip()
    ]
    pool.sort(
        key=lambda r: (-_float_or(r.get("currency_index"), 0.0), str(r.get("id") or ""))
    )
    return [dict(row) for row in pool[: max(0, int(limit))]]


def derive_questions(
    visible: Sequence[Mapping[str, Any]],
    *,
    pivot_year: int | None,
    target_year: int | None,
    limit: int,
    template: str | None = None,
    min_currency: float = DEFAULT_MIN_SUBJECT_CURRENCY,
    subject_eras: Sequence[str] = (),
) -> list[dict[str, Any]]:
    """Corpus-derived questions, each carrying the card it came from."""
    if limit <= 0:
        return []
    mode = "hindcast" if (pivot_year is not None and target_year is not None) else "open"
    text = template or (
        DEFAULT_QUESTION_TEMPLATE if mode == "hindcast" else DEFAULT_OPEN_TEMPLATE
    )
    subjects = rank_subjects(
        visible, limit=limit, min_currency=min_currency, eras=subject_eras
    )
    questions: list[dict[str, Any]] = []
    for subject in subjects:
        name = str(subject.get("name") or "").strip()
        questions.append(
            {
                "question": text.format(
                    subject=name,
                    pivot_year=pivot_year,
                    target_year=target_year,
                ).strip(),
                "subject_card_id": subject.get("id"),
                "subject_name": name,
                "mode": mode,
            }
        )
    return questions


def ground_truth_for(
    emerged: Sequence[Mapping[str, Any]], *, limit: int
) -> list[str]:
    """The record the judge grades a hindcast against, most-current first."""
    ranked = sorted(
        emerged,
        key=lambda r: (
            -_float_or(r.get("currency_index"), 0.0),
            _int_or_none(r.get("t_active_start")) or 0,
            str(r.get("id") or ""),
        ),
    )
    return [str(r.get("id")) for r in ranked[: max(0, int(limit))] if r.get("id")]


def normalise_arms(arms: Any) -> list[dict[str, Any]]:
    """Coerce the params' arm list into ``{head, register, grammar}`` dicts.

    An arm may be given as a mapping or as the shorthand string
    ``"head/register@grammar"`` so a slate stays readable in YAML.
    """
    out: list[dict[str, Any]] = []
    for arm in arms or []:
        if isinstance(arm, str):
            spec, _, grammar = arm.partition("@")
            head, _, register = spec.partition("/")
            out.append(
                {
                    "head": head.strip(),
                    "register": (register.strip() or None),
                    "grammar": (grammar.strip() or None),
                }
            )
            continue
        if not isinstance(arm, Mapping):
            continue
        grammar = arm.get("grammar")
        if isinstance(grammar, str) and grammar.strip().lower() in {"", "none", "null", "digest"}:
            grammar = None
        out.append(
            {
                "head": str(arm.get("head") or "").strip(),
                "register": (str(arm["register"]).strip() if arm.get("register") else None),
                "grammar": (str(grammar).strip() if grammar else None),
                "hearer": (str(arm["hearer"]).strip() if arm.get("hearer") else None),
            }
        )
    return [arm for arm in out if arm["head"]]


def build_slate(
    *,
    questions: Sequence[Mapping[str, Any]],
    arms: Sequence[Mapping[str, Any]],
    slate_id: str,
    pivot_year: int | None,
    target_year: int | None,
    ground_truth_ids: Sequence[str] = (),
    corpus_manifest_hash: str | None = None,
) -> list[TournamentCell]:
    """Questions × arms → cells, in a stable order.

    The cross product is deliberately total: an arm whose head is not built
    still gets its cell, so the slate records the *design* and the run records
    what the design could be afforded today. When the prophecy head lands, the
    same slate file yields the same cells and the runner simply stops skipping
    them.
    """
    cells: list[TournamentCell] = []
    for question in questions:
        for arm in arms:
            cells.append(
                TournamentCell(
                    slate_id=slate_id,
                    question=str(question.get("question") or "").strip(),
                    head=str(arm.get("head") or "").strip(),
                    register=arm.get("register"),
                    grammar=arm.get("grammar"),
                    hearer=arm.get("hearer"),
                    pivot_year=pivot_year,
                    target_year=target_year,
                    mode=str(question.get("mode") or "open"),  # type: ignore[arg-type]
                    subject_card_id=question.get("subject_card_id"),
                    ground_truth_ids=list(ground_truth_ids),
                    corpus_manifest_hash=corpus_manifest_hash,
                )
            )
    return [cell for cell in cells if cell.question and cell.head]


def slate_fingerprint(cells: Sequence[TournamentCell]) -> str:
    """One hash over the whole slate — the tournament round's identity."""
    return stable_hash([cell.cell_hash for cell in cells])


__all__ = [
    "DEFAULT_OPEN_TEMPLATE",
    "DEFAULT_QUESTION_TEMPLATE",
    "build_slate",
    "derive_questions",
    "ground_truth_for",
    "normalise_arms",
    "project",
    "rank_subjects",
    "slate_fingerprint",
    "split_at_pivot",
]
