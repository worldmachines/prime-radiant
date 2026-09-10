#!/usr/bin/env python
"""Mechanical Wikipedia backfill: pin every Wikipedia citation to an ``oldid``.

For every citation whose ``wiki_path`` is set, or whose ``author`` is exactly
``Wikipedia`` / ``Wikipedia contributors`` with a single-article ``work``
title, this resolves the *current* revision, snapshots it into the store, and
writes ``url`` / ``oldid`` / ``retrieved`` / ``snapshot_sha256`` back into the
card **by targeted text insertion on the citation's own lines** (block and
flow styles both preserved; see ``prime_radiant.provenance.yaml_edit``).

Nothing is guessed: aggregate titles (``A / B``), section notes (``X — Y``),
composite authors and pages that do not resolve (or resolve to a
disambiguation page) are skipped and listed in the report. No prose changes.

Every touched card is re-parsed and must (a) differ from the original only by
added provenance keys and (b) still validate as ``Machine(**yaml)``; otherwise
the card is left untouched and reported.

Usage::

    uv run python scripts/pin_wikipedia_citations.py --dry-run          # plan only, no network
    uv run python scripts/pin_wikipedia_citations.py --limit 20         # at most 20 fetches
    uv run python scripts/pin_wikipedia_citations.py --cards qanat-persia-700bce pellagra-us-south-1906
    uv run python scripts/pin_wikipedia_citations.py --report /path/report.json
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from prime_radiant.provenance.citations import (  # noqa: E402
    WIKIPEDIA_AUTHORS,
    snapshot_citation,
    wikipedia_target,
)
from prime_radiant.provenance.fetch import WikipediaFetcher  # noqa: E402
from prime_radiant.provenance.store import DEFAULT_STORE_ROOT, SnapshotStore  # noqa: E402
from prime_radiant.provenance.yaml_edit import (  # noqa: E402
    CitationNode,
    apply_insertions,
    find_citation_nodes,
    only_added_keys,
)
from prime_radiant.schema import Machine, MachineCardWarning  # noqa: E402

CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"


def _looks_wikipedia(cit: dict[str, Any]) -> bool:
    a = str(cit.get("author") or "").lower()
    return bool(cit.get("wiki_path")) or a.startswith("wikipedia")


def _validate(text: str) -> str | None:
    """Return an error string if ``text`` no longer parses as a Machine card."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", MachineCardWarning)
            Machine(**yaml.safe_load(text))
    except Exception as e:  # noqa: BLE001
        return f"{type(e).__name__}: {str(e)[:300]}"
    return None


def process_card(
    path: Path,
    store: SnapshotStore,
    *,
    wiki: WikipediaFetcher | None,
    today: date,
    dry_run: bool,
    fetch_budget: list[int] | None,
    cache: dict,
    report: dict[str, Any],
) -> bool:
    """Pin one card. Returns True if the file was rewritten."""
    text = path.read_text(encoding="utf-8")
    nodes = find_citation_nodes(text)
    edits: list[tuple[CitationNode, dict[str, Any]]] = []
    card_rep = report["cards"].setdefault(path.name, {"pinned": 0, "already": 0, "skipped": []})

    for node in nodes:
        cit = node.data
        if not _looks_wikipedia(cit):
            continue
        if cit.get("snapshot_sha256"):
            card_rep["already"] += 1
            continue
        target = wikipedia_target(cit)
        where = f"{path.name}:{node.line + 1}"
        if target is None:
            reason = "ambiguous or composite title/author"
            card_rep["skipped"].append({"line": node.line + 1, "author": cit.get("author"),
                                        "work": cit.get("work"), "reason": reason})
            report["skipped"].append({"where": where, "author": cit.get("author"),
                                      "work": cit.get("work"), "reason": reason})
            continue
        key = (target.lang, target.title)
        report["targets"].setdefault(f"{key[0]}:{key[1]}", {"citations": 0, "derived_from": target.derived_from,
                                                            "original": target.original})
        report["targets"][f"{key[0]}:{key[1]}"]["citations"] += 1
        if dry_run:
            card_rep["pinned"] += 1
            continue
        cache_key = ("title", target.lang, target.title)
        if cache_key not in cache and fetch_budget is not None and fetch_budget[0] <= 0:
            card_rep["skipped"].append({"line": node.line + 1, "author": cit.get("author"),
                                        "work": cit.get("work"), "reason": "fetch limit reached"})
            report["not_attempted"] += 1
            continue
        was_cached = cache_key in cache
        r = snapshot_citation(cit, store, wiki=wiki, today=today, wikipedia_only=True, _cache=cache)
        if not was_cached and r.status == "pinned" and fetch_budget is not None:
            fetch_budget[0] -= 1
        if r.ok:
            edits.append((node, r.fields))
            card_rep["pinned"] += 1
            if r.meta and r.meta.extra.get("redirected_from"):
                report["redirects"][f"{key[0]}:{key[1]}"] = r.meta.resolved_title
        else:
            entry = {"line": node.line + 1, "author": cit.get("author"), "work": cit.get("work"),
                     "title": f"{target.lang}:{target.title}", "reason": f"{r.status}: {r.reason}"}
            card_rep["skipped"].append(entry)
            report["skipped"].append(dict(entry, where=where))

    if dry_run or not edits:
        return False

    new_text = apply_insertions(text, edits)
    problems = only_added_keys(yaml.safe_load(text), yaml.safe_load(new_text))
    err = _validate(new_text)
    if problems or err:
        report["write_failures"].append({"card": path.name, "problems": problems[:10], "error": err})
        card_rep["pinned"] = 0
        return False
    path.write_text(new_text, encoding="utf-8")
    report["citations_pinned"] += len(edits)
    return True


def run(
    cards: list[Path],
    store: SnapshotStore,
    *,
    wiki: WikipediaFetcher | None = None,
    today: date | None = None,
    dry_run: bool = False,
    limit: int | None = None,
) -> dict[str, Any]:
    today = today or date.today()
    report: dict[str, Any] = {
        "dry_run": dry_run, "retrieved": today.isoformat(), "cards": {}, "targets": {},
        "skipped": [], "redirects": {}, "write_failures": [], "citations_pinned": 0,
        "cards_rewritten": [], "not_attempted": 0,
    }
    cache: dict = {}
    budget = [limit] if limit is not None else None
    if not dry_run and wiki is None:
        wiki = WikipediaFetcher()
    for path in cards:
        if process_card(path, store, wiki=wiki, today=today, dry_run=dry_run,
                        fetch_budget=budget, cache=cache, report=report):
            report["cards_rewritten"].append(path.name)
    # trim empty card entries for readability
    report["cards"] = {k: v for k, v in report["cards"].items()
                       if v["pinned"] or v["already"] or v["skipped"]}
    statuses = Counter(r.status for r in cache.values())
    report["fetch_statuses"] = dict(statuses)
    report["distinct_targets"] = len(report["targets"])
    report["derived_titles"] = {k: v for k, v in report["targets"].items()
                                if v["derived_from"] == "work-stripped"}
    if dry_run:
        report["citations_pinned"] = sum(v["pinned"] for v in report["cards"].values())
    report["citations_skipped"] = len(report["skipped"])
    report["store_bytes"] = store.total_bytes()
    return report


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cards", nargs="*", metavar="ID", help="card ids (default: whole corpus)")
    ap.add_argument("--cards-dir", type=Path, default=CARDS_DIR)
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE_ROOT)
    ap.add_argument("--dry-run", action="store_true", help="plan only; no network, no writes")
    ap.add_argument("--limit", type=int, default=None, help="max distinct pages fetched")
    ap.add_argument("--today", type=date.fromisoformat, default=None)
    ap.add_argument("--report", type=Path, default=None, help="write the JSON report here")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cards:
        paths = [args.cards_dir / f"{c}.yaml" for c in args.cards]
    else:
        paths = sorted(args.cards_dir.glob("*.yaml"))
    report = run(paths, SnapshotStore(args.store), today=args.today, dry_run=args.dry_run, limit=args.limit)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    mode = "DRY-RUN " if args.dry_run else ""
    print(f"{mode}citations pinned: {report['citations_pinned']}  skipped: {report['citations_skipped']}  "
          f"distinct targets: {report['distinct_targets']}  cards rewritten: {len(report['cards_rewritten'])}  "
          f"not attempted (limit): {report['not_attempted']}  store bytes: {report['store_bytes']}")
    if report["write_failures"]:
        print(f"WRITE FAILURES: {len(report['write_failures'])}", file=sys.stderr)
        for wf in report["write_failures"]:
            print(f"  {wf}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
