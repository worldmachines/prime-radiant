"""The Observatory's run report: coverage, gaps, top movers (WS2, plan §7).

The report is written for the person deciding whether to spend more budget, so
it leads with the three things that decision needs:

**Coverage** — how much of the corpus has a series at all, against the plan's
≥80% done-when bar. With one live source whose floor is 2015 and a bounded
request budget, the honest number today is small, and the report says so
against the bar rather than quietly reporting a percentage of what was
attempted.

**Gaps** — every card that came back empty, *with the titles that were tried*.
This is the actionable half: a gap caused by a bad surface form is a
term-derivation fix, a gap caused by an exhausted budget is a rerun, and a gap
caused by a machine with no encyclopedia article is a finding about the
machine. The three look identical in a coverage percentage and completely
different here.

**Top movers** — the largest rises and falls between the first and second half
of each series' own window, on the ``normalized`` (shape) column so a
40,000-view machine and a 4M-view machine are compared on the same axis. This
is the column that WS3's ``RENDERED_IRRELEVANT`` test will eventually read, so
seeing it early is worth the twenty lines.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Mapping, Sequence

from prime_radiant.salience.harvest import (
    STATUS_ERROR,
    STATUS_NOT_FETCHED,
    STATUS_NOT_FOUND,
    STATUS_OK,
)


def _fmt(value: Any, digits: int = 3) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def compute_movers(
    rows: Sequence[Mapping[str, Any]],
    *,
    top_n: int = 10,
) -> list[dict[str, Any]]:
    """Second-half mean minus first-half mean of ``normalized``, per series.

    Split at the series' own midpoint rather than a fixed calendar year, so a
    series that only covers 2022-2026 is still measured against itself.
    Series shorter than four points are skipped — a two-point "trend" is a
    line through noise.
    """
    grouped: dict[tuple[str, str], list[Mapping[str, Any]]] = defaultdict(list)
    for row in rows or []:
        grouped[(str(row.get("card_id")), str(row.get("source")))].append(row)

    movers: list[dict[str, Any]] = []
    for (card_id, source), series in grouped.items():
        series = sorted(series, key=lambda r: str(r.get("period")))
        if len(series) < 4:
            continue
        mid = len(series) // 2
        first = [float(r.get("normalized") or 0.0) for r in series[:mid]]
        second = [float(r.get("normalized") or 0.0) for r in series[mid:]]
        delta = (sum(second) / len(second)) - (sum(first) / len(first))
        movers.append(
            {
                "card_id": card_id,
                "source": source,
                "term": series[0].get("term"),
                "delta": delta,
                "first_half": sum(first) / len(first),
                "second_half": sum(second) / len(second),
                "from": series[0].get("period"),
                "to": series[-1].get("period"),
                "n_points": len(series),
            }
        )
    movers.sort(key=lambda m: (-m["delta"], m["card_id"]))
    if top_n <= 0:
        return movers
    risers = movers[:top_n]
    fallers = [m for m in movers[-top_n:] if m not in risers]
    return risers + list(reversed(fallers))


def build_manifest(
    *,
    term_sets: Sequence[Mapping[str, Any]],
    selected: Sequence[str],
    harvest_log: Mapping[str, Any],
    series_stats: Mapping[str, Any],
    bench: Mapping[str, Any] | None,
    disabled_sources: Sequence[Mapping[str, Any]],
    params: Mapping[str, Any],
) -> dict[str, Any]:
    """Machine-readable twin of the report."""
    corpus_cards = len(term_sets)
    covered = int(series_stats.get("cards") or 0)
    return {
        "workstream": "WS2 — Salience Observatory",
        "corpus_cards": corpus_cards,
        "cards_selected_for_harvest": len(selected),
        "cards_with_series": covered,
        "coverage_of_corpus": (covered / corpus_cards) if corpus_cards else 0.0,
        "coverage_of_selected": (covered / len(selected)) if selected else 0.0,
        "coverage_target": 0.8,
        "harvest": dict(harvest_log),
        "series": {k: v for k, v in series_stats.items() if k != "source_max"},
        "source_max": series_stats.get("source_max", {}),
        "disabled_sources": [dict(d) for d in disabled_sources],
        "saliencebench": (
            {k: v for k, v in (bench or {}).items() if k != "cases"} if bench else None
        ),
        "params": {
            "terms": dict((params or {}).get("terms") or {}),
            "harvest": {
                k: v
                for k, v in ((params or {}).get("harvest") or {}).items()
                if k != "transport"
            },
        },
    }


def render_report(
    *,
    term_sets: Sequence[Mapping[str, Any]],
    selected: Sequence[str],
    results: Sequence[Mapping[str, Any]],
    rows: Sequence[Mapping[str, Any]],
    harvest_log: Mapping[str, Any],
    series_stats: Mapping[str, Any],
    bench: Mapping[str, Any] | None,
    disabled_sources: Sequence[Mapping[str, Any]],
    manifest: Mapping[str, Any],
    top_n: int = 10,
) -> str:
    """Render the markdown run report."""
    lines: list[str] = []
    add = lines.append

    add("# Salience Observatory — run report")
    add("")
    add("WS2 (`docs/PLAN_TRUNK_AND_HEADS.md` §7). One live source; three gated.")
    add("")

    # --- coverage ------------------------------------------------------- #
    corpus = len(term_sets)
    covered = int(series_stats.get("cards") or 0)
    add("## Coverage")
    add("")
    add("| metric | value |")
    add("| --- | --- |")
    add(f"| cards in corpus | {corpus} |")
    add(f"| term sets derived | {corpus} |")
    add(f"| cards selected for harvest | {len(selected)} |")
    add(f"| cards with ≥1 series | {covered} |")
    add(
        f"| coverage of selected | "
        f"{_fmt(manifest.get('coverage_of_selected'), 3)} |"
    )
    add(
        f"| coverage of corpus (plan bar ≥0.80) | "
        f"{_fmt(manifest.get('coverage_of_corpus'), 3)} |"
    )
    add(f"| series rows | {series_stats.get('rows', 0)} |")
    add("")
    add(
        "The corpus-wide bar is not met and cannot be met by this source alone: "
        "Wikipedia pageviews begin 2015-07, so pre-modern cards have no arc to "
        "harvest. Meeting §7's ≥80% needs a century-scale source, which is what "
        "the licensing decision below unblocks."
    )
    add("")

    # --- budget --------------------------------------------------------- #
    add("## Budget")
    add("")
    add("| metric | value |")
    add("| --- | --- |")
    add(f"| requests allowed | {harvest_log.get('budget_max')} |")
    add(f"| requests spent | {harvest_log.get('requests_spent')} |")
    add(f"| requests remaining | {harvest_log.get('budget_remaining')} |")
    add(f"| cache hits (free) | {harvest_log.get('cache_hits')} |")
    add(f"| cache records written | {harvest_log.get('cache_written')} |")
    add(f"| cache size | {harvest_log.get('cache_size')} |")
    add(f"| budget exhausted | {harvest_log.get('budget_exhausted')} |")
    if harvest_log.get("stopped_at_card"):
        add(f"| stopped at card | `{harvest_log.get('stopped_at_card')}` |")
    add("")
    add(
        "Re-running with unchanged inputs spends **zero** requests: every "
        "answer is keyed on a request fingerprint and replayed from the "
        "committed cache. A budget that ran out resumes at the card above."
    )
    add("")

    # --- sources -------------------------------------------------------- #
    add("## Sources")
    add("")
    add("| source | state | detail |")
    add("| --- | --- | --- |")
    per_source = harvest_log.get("per_source") or {}
    for name in sorted(per_source):
        stats = per_source[name]
        add(
            f"| `{name}` | live | "
            f"{stats.get('ok', 0)} ok, {stats.get('not_found', 0)} not-found, "
            f"{stats.get('errors', 0)} errors, "
            f"{stats.get('requests_spent', 0)} requests, "
            f"{stats.get('cache_hits', 0)} cache hits |"
        )
    for entry in disabled_sources or []:
        add(f"| `{entry.get('source')}` | **NOT FETCHED** | {entry.get('reason')} |")
    add("")

    # --- gaps ----------------------------------------------------------- #
    add("## Gaps")
    add("")
    with_series = {str(r.get("card_id")) for r in rows or []}
    attempted: dict[str, list[str]] = defaultdict(list)
    statuses: dict[str, list[str]] = defaultdict(list)
    for result in results or []:
        card = str(result.get("card_id"))
        attempted[card].append(str(result.get("term")))
        statuses[card].append(str(result.get("status")))
    gap_rows: list[tuple[str, str, str]] = []
    for card in selected:
        if card in with_series:
            continue
        tried = attempted.get(card) or []
        seen = statuses.get(card) or []
        if not tried:
            reason = "not attempted — budget exhausted before this card"
        elif STATUS_NOT_FOUND in seen and STATUS_OK not in seen:
            reason = "every title candidate 404'd"
        elif STATUS_ERROR in seen:
            reason = "transport error after retries"
        elif STATUS_NOT_FETCHED in seen:
            reason = "only gated sources planned for this card"
        else:
            reason = "series shorter than the minimum point count"
        gap_rows.append((card, ", ".join(f"`{t}`" for t in tried) or "—", reason))
    if gap_rows:
        add("| card | titles tried | reason |")
        add("| --- | --- | --- |")
        for card, tried, reason in gap_rows:
            add(f"| `{card}` | {tried} | {reason} |")
    else:
        add("No gaps among the selected cards.")
    add("")

    # --- movers --------------------------------------------------------- #
    add("## Top movers")
    add("")
    add(
        "Second-half minus first-half mean of `normalized` (each series against "
        "its own window). Positive = rising attention."
    )
    add("")
    movers = compute_movers(rows, top_n=top_n)
    if movers:
        add("| card | term | Δ | first half | second half | window | n |")
        add("| --- | --- | ---: | ---: | ---: | --- | ---: |")
        for m in movers:
            add(
                f"| `{m['card_id']}` | {m['term']} | {m['delta']:+.3f} | "
                f"{_fmt(m['first_half'])} | {_fmt(m['second_half'])} | "
                f"{m['from']}→{m['to']} | {m['n_points']} |"
            )
    else:
        add("No series long enough to measure a trend (need ≥4 points).")
    add("")

    # --- bench ---------------------------------------------------------- #
    add("## SalienceBench v0 — peak decade")
    add("")
    if not bench:
        add("Not run (no fixture supplied).")
    else:
        hit_rate = bench.get("hit_rate")
        baseline = bench.get("majority_baseline")
        add(
            f"**Hit rate {_fmt(hit_rate, 2) if hit_rate is not None else '—'}** "
            f"({bench.get('hits', 0)}/{bench.get('scored', 0)} scored; "
            f"{bench.get('no_data', 0)} no-data, "
            f"{bench.get('out_of_window', 0)} out-of-window "
            f"of {bench.get('n_cases', 0)} cases). "
            f"Window decades: {bench.get('window_decades')}."
        )
        add("")
        if baseline is not None:
            verdict = (
                "**beats** it"
                if bench.get("beats_majority_baseline")
                else "**does not beat** it"
            )
            add(
                f"Majority-class baseline (always answer the most common "
                f"expected decade): **{_fmt(baseline, 2)}**. The observatory "
                f"{verdict}. With a 2015-floor source most cases expect the "
                f"same decade, so this baseline is high by construction — "
                f"which is an argument about the instrument, not the corpus."
            )
            add("")
        disagreements = bench.get("peak_trend_disagreements")
        if disagreements:
            add(
                f"**{disagreements} case(s) peak in one decade but hold their "
                f"attention mass in another.** The peak is a max over months, "
                f"so a single news spike outranks a decade-long plateau; the "
                f"`mean` column below is where the mass actually sits. This is "
                f"a property of pageviews — they measure lookup demand, which "
                f"is event-driven, not sustained presence."
            )
            add("")
        add("| case | expected | peak | mean | trend | status | rationale |")
        add("| --- | ---: | --- | --- | --- | --- | --- |")
        for case in bench.get("cases") or []:
            expected = case.get("expected_peak_decade")
            observed = (
                f"{case.get('peak_decade')}s ({case.get('peak_period')})"
                if case.get("peak_decade") is not None
                else "—"
            )
            mean_decade = case.get("mean_peak_decade")
            add(
                f"| {case.get('label')} | {expected}s | {observed} | "
                f"{f'{mean_decade}s' if mean_decade is not None else '—'} | "
                f"{case.get('trend') or '—'} | "
                f"{case.get('status')} | {case.get('rationale') or ''} |"
            )
    add("")

    # --- open decision -------------------------------------------------- #
    add("## Open decision — source licensing (plan §14, question 2)")
    add("")
    add(
        "Three sources are implemented and switched off pending the user's "
        "licensing call. Each plans real, fingerprinted requests today and "
        "returns `not_fetched` instead of opening a socket."
    )
    add("")
    for entry in disabled_sources or []:
        add(f"- **`{entry.get('source')}`** — {entry.get('reason')}")
    add("")
    add(
        "Flipping `enabled: true` in `conf/base/parameters_salience.yml` (plus a "
        "transport) is the whole change: the fingerprint, cache, normalizer, "
        "table and report already handle their granularities. Books ngrams and "
        "Chronicling America are what move corpus coverage past the §7 bar and "
        "make SalienceBench score a real decade range instead of 2010s-vs-2020s."
    )
    add("")
    return "\n".join(lines) + "\n"


__all__ = ["build_manifest", "compute_movers", "render_report"]
