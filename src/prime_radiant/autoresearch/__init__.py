"""WS5 — the per-head tournament / eval harness (plan §10, §16.3).

The six ``autoresearch`` Kedro nodes were specced for *prediction only*:
propose machine stubs, score them against held-out cards, rank prompt
variants. Decision E (2026-07-18) generalised them into **a per-head eval
harness**: the thing under evaluation is now :func:`prime_radiant.trunk.api.ask`
itself, and a tournament is a declarative slate of *cells*.

A **cell** is one fully-specified invocation of the trunk::

    {question, pivot_year, head, register, grammar}

Crossing a set of derived questions with a set of *arms* (head × register ×
grammar) gives the slate. Each cell is run through ``ask()``, judged against
the rubric that matches its head, and aggregated into a league table whose
rows are the tournament's axes — including the plan §16.3 ``path_grammar``
axis, which is why "which ontology feels best" is an empirical question here
rather than a hardcoded default.

Module map
----------

===================  ========================================================
:mod:`cells`         the cell / run / verdict record types and their hashes
:mod:`slate`         holdout selection, question derivation, slate assembly
:mod:`cache`         content-addressed cache — re-runs never re-spend
:mod:`runner`        cells → ``ask()`` → :class:`~cells.CellRun`
:mod:`rubrics`       head → judge rubric (files on disk + the built-in one)
:mod:`judge`         Opus verdicts: one call per cell, strict JSON, one repair
:mod:`calibration`   anchor replicas → judge-drift reading
:mod:`league`        verdicts → per-head/register/grammar league table
:mod:`report`        league table + calibration → markdown artefact
===================  ========================================================

Three disciplines run through all of it:

**Determinism (trunk invariant 1).** Every run records the corpus manifest
hash, the provider/model ids, and a hash of the head prompt it was given.
Those go into the cache key, so re-running an unchanged tournament re-spends
nothing and a changed corpus invalidates cleanly.

**Availability, not assumption.** Heads are resolved from
:mod:`prime_radiant.trunk.heads` at slate-run time. A cell whose head is not
built yet is *skipped with a recorded reason* — never an error — so the same
slate can be written today and re-run when the prophecy head lands.

**Budgets are execution-time.** The slate is the full experimental design;
``max_runnable_cells`` and ``max_calls`` defer the surplus rather than
shrinking the design, so the report always shows what was *intended* next to
what was *afforded*.
"""

from .cells import CellRun, CellStatus, JudgeTask, TournamentCell, Verdict
from .harness import TournamentResult, run_tournament

__all__ = [
    "CellRun",
    "CellStatus",
    "JudgeTask",
    "TournamentCell",
    "TournamentResult",
    "Verdict",
    "run_tournament",
]
