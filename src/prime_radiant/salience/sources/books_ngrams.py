"""Google Books ngrams — **NOT FETCHED** (licensing decision open).

The plan (§7) wants this source most: it is the only one with a multi-century
window, which is the only way MM-era cards get a salience arc at all. Wikipedia
starts in 2015; Books ngrams start around 1500.

What is open, and why this module does not decide it:

* The public ngram **dataset dumps** are distributed under CC BY 3.0 —
  attribution, redistribution terms, and a per-file size in the tens of GB.
* The **ngrams viewer endpoint** that returns a compact JSON series is not a
  documented public API and carries no stated licence for programmatic use.

Taking the second because it is convenient would be resolving a licensing
question by expedience, and the artifact this feeds (SalienceBench) is meant to
be publishable. Plan §14 open question 2 names this as the user's call.

**What flips on when it is decided.** Set
``salience.sources.books_ngrams.enabled: true`` and supply the fetch path the
decision permits:

* *dump path* — add a local dump reader as the transport; ``plan()`` already
  emits one request per term with the corpus id in ``options``, and the
  fingerprint already covers corpus + window, so a dump-backed fetch needs no
  interface change;
* *endpoint path* — pass the shared :class:`RequestsTransport` and implement
  ``fetch`` against the JSON series.

Either way the shape landing in ``salience_series`` is the same: yearly (or
decade-aggregated) relative frequency, normalized per-source like every other
series. Nothing downstream — normalize, the table, the report, SalienceBench —
changes.
"""

from __future__ import annotations

from dataclasses import dataclass

from prime_radiant.salience.sources._gated import GatedHarvester


@dataclass
class BooksNgramsHarvester(GatedHarvester):
    """Per-year relative frequency of a term in the Google Books corpus."""

    name: str = "books_ngrams"
    source_version: str = "ngrams-v3"
    fetches: bool = False
    granularity: str = "year"
    start: str = "1800"
    end: str = "2019"
    corpus: str = "en-2019"
    default_disabled_reason: str = (
        "NOT FETCHED — Google Books ngrams licensing decision open "
        "(plan §14 open question 2)"
    )
    licensing_note: str = (
        "NOT FETCHED. Dumps are CC BY 3.0 (attribution + redistribution terms); "
        "the viewer endpoint has no stated licence for programmatic use. "
        "The user owns this decision; enable via "
        "salience.sources.books_ngrams.enabled once made."
    )


__all__ = ["BooksNgramsHarvester"]
