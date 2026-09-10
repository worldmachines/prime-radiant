#!/usr/bin/env python
"""Decision D2 pass (i): pin the citations that already carry a URL or a DOI.

The Wikipedia backfill (``scripts/pin_wikipedia_citations.py``) pinned every
citation that named an article. This is the same mechanical pass one step
further out: for a citation whose ``url``/``doi`` field is set, or whose
``work``/``notes`` prose writes down exactly one resolvable ``https://`` URL or
DOI, fetch it through ``prime_radiant.provenance`` (PDF extraction and the
Wayback fallback included) and write ``url``/``doi``, ``archive_url`` when the
body came from a capture, ``retrieved`` and ``snapshot_sha256`` back onto the
citation's own lines.

**Nothing is guessed.** The identifier must be *written in the card*; no title
is looked up and no host is inferred. Three cases are skipped and listed rather
than resolved (see ``provenance.citations.url_doi_target``):

* a citation naming two identifiers — ``https://gitcoin.co; https://optimism.io/rpgf``
  is two works, and picking one would be a guess about which the claim rests on;
* a ``notes`` field that is the transcript of a *failed* pin attempt (the exact
  ``snapshot_sources.py`` command, HTTP 403, "pin fields left UNSET") — that URL
  is evidence about a fetch, not the citation's identity, and in one case the DOI
  in the note belongs to a companion paper rather than to the book being cited;
* a fetch that fails even after the Wayback fallback — reported with its HTTP
  status and the archive's reason, citation left untouched.

Write-path guarantees, unchanged from the Wikipedia pass: only citation lines
change (``only_added_keys`` proves the parsed document gained nothing but
provenance keys inside citation mappings), every touched card still validates as
``Machine(**yaml)``, and a card failing either check is left alone and reported.

Usage::

    uv run python scripts/pin_url_doi_citations.py --dry-run --report /tmp/plan.json
    uv run python scripts/pin_url_doi_citations.py --limit 10
    uv run python scripts/pin_url_doi_citations.py --cards post-credentialism-network-class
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
    PinResult,
    UrlDoiTarget,
    snapshot_target,
    url_doi_target,
)
from prime_radiant.provenance.store import DEFAULT_STORE_ROOT, SnapshotStore  # noqa: E402
from prime_radiant.provenance.yaml_edit import (  # noqa: E402
    CitationNode,
    apply_insertions,
    find_citation_nodes,
    only_added_keys,
)
from prime_radiant.schema import Machine, MachineCardWarning  # noqa: E402

CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"


def _validate(text: str) -> str | None:
    """Return an error string if ``text`` no longer parses as a Machine card."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", MachineCardWarning)
            Machine(**yaml.safe_load(text))
    except Exception as e:  # noqa: BLE001
        return f"{type(e).__name__}: {str(e)[:300]}"
    return None


def _skip(report: dict[str, Any], card_rep: dict[str, Any], node: CitationNode,
          cit: dict[str, Any], where: str, reason: str, **extra: Any) -> None:
    entry = {"line": node.line + 1, "author": cit.get("author"),
             "work": (cit.get("work") or "")[:120], "reason": reason, **extra}
    card_rep["skipped"].append(entry)
    report["skipped"].append(dict(entry, where=where))


def process_card(
    path: Path,
    store: SnapshotStore,
    *,
    session: Any = None,
    limiter: Any = None,
    today: date,
    dry_run: bool,
    allow_archive: bool = True,
    fetch_budget: list[int] | None,
    cache: dict[tuple, PinResult],
    report: dict[str, Any],
) -> bool:
    """Pin one card. Returns True if the file was rewritten."""
    text = path.read_text(encoding="utf-8")
    nodes = find_citation_nodes(text)
    edits: list[tuple[CitationNode, dict[str, Any]]] = []
    card_rep = report["cards"].setdefault(path.name, {"pinned": 0, "already": 0, "skipped": []})

    for node in nodes:
        cit = node.data
        if cit.get("snapshot_sha256"):
            card_rep["already"] += 1
            continue
        scan = url_doi_target(cit)
        where = f"{path.name}:{node.line + 1}"
        if scan.target is None:
            # Only report the citations this pass was ever about: a card is full
            # of book references with no identifier, and listing all of them as
            # "skipped" would bury the ones a human should look at.
            if scan.candidates:
                _skip(report, card_rep, node, cit, where, scan.reason,
                      candidates=list(scan.candidates))
            continue

        target: UrlDoiTarget = scan.target
        label = f"{target.kind}:{target.value}"
        report["candidates"] += 1
        tgt_rep = report["targets"].setdefault(
            label, {"citations": 0, "source_field": target.source_field, "status": "planned"})
        tgt_rep["citations"] += 1

        if dry_run:
            card_rep["pinned"] += 1
            continue

        if target.key not in cache and fetch_budget is not None and fetch_budget[0] <= 0:
            _skip(report, card_rep, node, cit, where, "fetch limit reached", target=label)
            report["not_attempted"] += 1
            continue

        was_cached = target.key in cache
        r = snapshot_target(target, store, session=session, limiter=limiter, today=today,
                            allow_archive=allow_archive, _cache=cache)
        if not was_cached and r.status == "pinned" and fetch_budget is not None:
            fetch_budget[0] -= 1
        tgt_rep["status"] = r.status
        if r.ok:
            edits.append((node, r.fields))
            card_rep["pinned"] += 1
            if r.fields.get("archive_url"):
                report["archive_rescues"][label] = r.fields["archive_url"]
        else:
            tgt_rep["reason"] = r.reason
            _skip(report, card_rep, node, cit, where, f"{r.status}: {r.reason}",
                  target=label, http_status=r.http_status)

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
    session: Any = None,
    limiter: Any = None,
    today: date | None = None,
    dry_run: bool = False,
    limit: int | None = None,
    allow_archive: bool = True,
) -> dict[str, Any]:
    today = today or date.today()
    report: dict[str, Any] = {
        "dry_run": dry_run, "retrieved": today.isoformat(), "cards": {}, "targets": {},
        "skipped": [], "archive_rescues": {}, "write_failures": [], "citations_pinned": 0,
        "cards_rewritten": [], "not_attempted": 0, "candidates": 0,
        "store_bytes_before": store.total_bytes(), "store_count_before": len(store),
    }
    cache: dict[tuple, PinResult] = {}
    budget = [limit] if limit is not None else None
    for path in cards:
        if process_card(path, store, session=session, limiter=limiter, today=today, dry_run=dry_run,
                        allow_archive=allow_archive, fetch_budget=budget, cache=cache,
                        report=report):
            report["cards_rewritten"].append(path.name)
    report["cards"] = {k: v for k, v in report["cards"].items()
                       if v["pinned"] or v["skipped"]}
    report["fetch_statuses"] = dict(Counter(r.status for r in cache.values()))
    report["distinct_targets"] = len(report["targets"])
    if dry_run:
        report["citations_pinned"] = sum(v["pinned"] for v in report["cards"].values())
    report["citations_skipped"] = len(report["skipped"])
    report["store_bytes"] = store.total_bytes()
    report["store_count"] = len(store)
    return report


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cards", nargs="*", metavar="ID", help="card ids (default: whole corpus)")
    ap.add_argument("--cards-dir", type=Path, default=CARDS_DIR)
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE_ROOT)
    ap.add_argument("--dry-run", action="store_true", help="plan only; no network, no writes")
    ap.add_argument("--limit", type=int, default=None, help="max distinct sources fetched")
    ap.add_argument("--today", type=date.fromisoformat, default=None)
    ap.add_argument("--no-archive", action="store_true", help="never fall back to the Wayback capture")
    ap.add_argument("--report", type=Path, default=None, help="write the JSON report here")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cards:
        paths = [args.cards_dir / f"{c}.yaml" for c in args.cards]
    else:
        paths = sorted(args.cards_dir.glob("*.yaml"))
    report = run(paths, SnapshotStore(args.store), today=args.today, dry_run=args.dry_run,
                 limit=args.limit, allow_archive=not args.no_archive)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    mode = "DRY-RUN " if args.dry_run else ""
    print(f"{mode}candidates: {report['candidates']}  pinned: {report['citations_pinned']}  "
          f"skipped: {report['citations_skipped']}  distinct targets: {report['distinct_targets']}  "
          f"cards rewritten: {len(report['cards_rewritten'])}  "
          f"not attempted (limit): {report['not_attempted']}  "
          f"store: {report['store_count_before']}→{report['store_count']} snapshots, "
          f"{report['store_bytes_before']}→{report['store_bytes']} bytes")
    for entry in report["skipped"]:
        print(f"  SKIP {entry['where']}  {entry['reason']}")
    if report["write_failures"]:
        print(f"WRITE FAILURES: {len(report['write_failures'])}", file=sys.stderr)
        for wf in report["write_failures"]:
            print(f"  {wf}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
