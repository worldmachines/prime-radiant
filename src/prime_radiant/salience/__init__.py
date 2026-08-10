"""WS2 — the Salience Observatory.

Spec: ``docs/PLAN_TRUNK_AND_HEADS.md`` §7.

The Observatory measures **how loud each machine is in the public record over
time**, so that three things downstream stop being vibes:

* the prophecy judge's top dimension (``salience_anticipation``, weight .30);
* the Divergence Ledger's ``RENDERED_IRRELEVANT`` verdict (WS3) — a question
  whose salience series collapsed is irrelevant regardless of correctness;
* hindcast tournaments, which need a ground-truth salience landscape at the
  target year rather than only an event record.

Module map::

    terms.py        card → ordered query terms (deterministic, no model calls)
    harvest.py      the source-agnostic seam: request, result, cache, budget
    sources/        one module per source; only Wikipedia fetches today
    normalize.py    per-source scaling so series are comparable
    duckdb_io.py    the salience_series table + its Kedro dataset
    bench.py        SalienceBench v0 — peak-decade scoring against a fixture
    report.py       coverage / gaps / top movers, as markdown

Two invariants hold across the package:

1. **No model calls anywhere.** Term derivation is a pure function of the
   corpus. The plan's optional "model-expansion pass" over synonyms is
   deliberately *not* implemented — it would make the term sets
   irreproducible, and every downstream number is keyed on ``term_set_id``.
2. **The network is a seam, not a dependency.** Every harvester takes a
   transport; the tests pass a fake one and never open a socket.
"""

from __future__ import annotations

from prime_radiant.salience.terms import (
    TERM_RULES_VERSION,
    TermSet,
    derive_term_set,
    derive_term_sets,
)

__all__ = [
    "TERM_RULES_VERSION",
    "TermSet",
    "derive_term_set",
    "derive_term_sets",
]
