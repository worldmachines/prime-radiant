#!/usr/bin/env python
"""Fetch a source once and file it in the content-addressed snapshot store.

Authors run this at authoring time; the printed YAML fragment is what goes
into the citation (``url`` / ``oldid`` / ``doi`` + ``retrieved`` +
``snapshot_sha256``). Verification afterwards is offline (``--verify``).
Full description: ``docs/PROVENANCE.md``.

Usage::

    uv run python scripts/snapshot_sources.py --wikipedia "Qanat"
    uv run python scripts/snapshot_sources.py --wikipedia "Pflegeversicherung (Deutschland)" --lang de
    uv run python scripts/snapshot_sources.py --oldid 1291847362
    uv run python scripts/snapshot_sources.py --url https://example.org/report.html
    uv run python scripts/snapshot_sources.py --url https://example.org/report.pdf   # PDF, extracted
    uv run python scripts/snapshot_sources.py --doi 10.1038/s41586-020-2649-2
    uv run python scripts/snapshot_sources.py --card qanat-persia-700bce      # every pinnable citation
    uv run python scripts/snapshot_sources.py --verify [card-id ...]         # offline quoted_span check
    uv run python scripts/snapshot_sources.py --stats | --rebuild-index

``--url`` and ``--doi`` extract PDFs as well as HTML, and fall back to the
closest Wayback capture when the live host blocks us (403/429/5xx or a
connection error). The output always says which path was taken — live or
archive, page or PDF — and a capture fetch also prints the ``archive_url`` to
record on the citation. With no capture available the original error stands and
the source is honestly unpinnable.

Common flags: ``--dry-run`` (resolve, print, fetch nothing), ``--limit N`` (cap
fetches), ``--store PATH`` (default ``data/02_intermediate/source_snapshots``),
``--today YYYY-MM-DD`` (the ``retrieved`` date; defaults to today),
``--no-archive`` (never use the Wayback fallback).
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from prime_radiant.provenance.citations import (  # noqa: E402
    PinResult,
    snapshot_citation,
    wikipedia_target,
)
from prime_radiant.provenance.fetch import (  # noqa: E402
    WikipediaFetcher,
    fetch_doi,
    fetch_url,
)
from prime_radiant.provenance.store import DEFAULT_STORE_ROOT, SnapshotStore  # noqa: E402
from prime_radiant.provenance.verify import find_span  # noqa: E402
from prime_radiant.provenance.yaml_edit import find_citation_nodes  # noqa: E402

CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"


def _fragment(fields: dict) -> str:
    """The YAML the author pastes into the citation."""
    order = ("url", "oldid", "doi", "archive_url", "retrieved", "snapshot_sha256")
    parts = []
    for k in order:
        if k in fields and fields[k] is not None:
            v = fields[k]
            parts.append(f"{k}: {v}" if isinstance(v, int) else f'{k}: "{v}"')
    return ", ".join(parts)


def _path_note(meta) -> str:
    """How the body was actually obtained — live or archive, page or PDF."""
    extra = getattr(meta, "extra", None) or {}
    bits = []
    if extra.get("fetched_via") == "wayback":
        stamp = extra.get("archive_timestamp") or "?"
        why = extra.get("live_fetch_failure") or "blocked"
        bits.append(f"via WAYBACK capture {stamp} — the live URL failed ({why})")
    elif extra.get("fetched_via") == "live":
        bits.append("via live fetch")
    if getattr(meta, "content_type", None) in {"application/pdf", "application/x-pdf"}:
        pages = extra.get("pdf_pages")
        bits.append(f"PDF, {pages} pages" if pages else "PDF")
    return "; ".join(bits)


def _print_result(label: str, r: PinResult) -> None:
    if r.ok:
        m = r.meta
        print(f"[{r.status}] {label} -> {m.resolved_title or m.resolved_url} "
              f"({m.text_length} chars, sha256 {m.sha256[:12]}…)")
        note = _path_note(m)
        if note:
            print(f"    {note}")
        print(f"    {_fragment(r.fields)}")
    else:
        print(f"[{r.status}] {label}: {r.reason}")


def cmd_single(args, store: SnapshotStore, today: date) -> int:
    """--wikipedia / --oldid / --url / --doi."""
    if args.wikipedia:
        cit = {"author": "Wikipedia contributors", "work": args.wikipedia,
               "wiki_path": None}
        target = wikipedia_target(cit)
        if target is None:
            print(f"not a single-article title: {args.wikipedia!r}")
            return 2
        target = type(target)(lang=args.lang or target.lang, title=target.title,
                              derived_from=target.derived_from, original=target.original)
        label = f"{target.lang}:{target.title}"
        if args.dry_run:
            print(f"[dry-run] would fetch current revision of {label}")
            return 0
        wiki = WikipediaFetcher(lang=target.lang)
        cit = {"author": "Wikipedia contributors", "work": target.title,
               "wiki_path": f"https://{target.lang}.wikipedia.org/wiki/{target.title.replace(' ', '_')}"}
        r = snapshot_citation(cit, store, wiki=wiki, today=today)
        _print_result(label, r)
        return 0 if r.ok else 1
    if args.oldid:
        lang = args.lang or "en"
        label = f"{lang}:oldid={args.oldid}"
        if args.dry_run:
            print(f"[dry-run] would fetch {label}")
            return 0
        cit = {"author": "Wikipedia contributors", "work": "", "oldid": args.oldid,
               "url": f"https://{lang}.wikipedia.org/w/index.php?oldid={args.oldid}"}
        r = snapshot_citation(cit, store, wiki=WikipediaFetcher(lang=lang), today=today)
        _print_result(label, r)
        return 0 if r.ok else 1
    if args.url or args.doi:
        label = args.url or f"doi:{args.doi}"
        if args.dry_run:
            print(f"[dry-run] would fetch {label}")
            return 0
        archive = not args.no_archive
        try:
            fr = (fetch_doi(args.doi, allow_archive=archive) if args.doi
                  else fetch_url(args.url, allow_archive=archive))
        except Exception as e:  # noqa: BLE001 - the honest error IS the output
            print(f"[error] {label}: {type(e).__name__}: {e}")
            print("    live fetch failed and no Wayback capture is available — leave the pin "
                  "fields unset and record this command and error in the citation's `notes`.")
            return 1
        if fr.missing or not fr.text:
            why = fr.extra.get("pdf_error")
            print(f"[{'missing' if fr.missing else 'unsupported'}] {label}: "
                  f"HTTP {fr.fetch_status}, content-type {fr.content_type}"
                  + (f" — {why}" if why else ""))
            if fr.extra.get("archive_note"):
                print(f"    archive fallback: {fr.extra['archive_note']}")
            print("    this source is honestly unpinnable — leave the pin fields unset and record "
                  "the command and this error in the citation's `notes`; never invent an identifier.")
            return 1
        meta = store.put(fr.text, fr.meta(today.isoformat()))
        fields = {"url": fr.url, "doi": fr.doi, "retrieved": meta.retrieved,
                  "snapshot_sha256": meta.sha256}
        if fr.extra.get("archive_url"):
            fields["archive_url"] = fr.extra["archive_url"]
        print(f"[pinned] {label} -> {fr.resolved_url} ({meta.text_length} chars)")
        note = _path_note(meta)
        if note:
            print(f"    {note}")
        print(f"    {_fragment(fields)}")
        return 0
    return 2


def _load_card_text(card_id: str) -> tuple[Path, str]:
    p = CARDS_DIR / f"{card_id}.yaml"
    if not p.exists():
        p = Path(card_id)
    return p, p.read_text(encoding="utf-8")


def cmd_card(args, store: SnapshotStore, today: date) -> int:
    """--card: snapshot every pinnable citation; print fragments; never writes the card."""
    fetched = 0
    cache: dict = {}
    wiki = WikipediaFetcher()
    rc = 0
    for card_id in args.card:
        path, text = _load_card_text(card_id)
        print(f"== {path.name}")
        for node in find_citation_nodes(text):
            cit = node.data
            if cit.get("snapshot_sha256") and store.has(cit["snapshot_sha256"]):
                continue
            target = wikipedia_target(cit)
            has_id = target or cit.get("oldid") or cit.get("doi") or cit.get("url")
            if not has_id:
                continue
            label = f"line {node.line + 1}: {cit.get('author')} — {cit.get('work')}"
            if args.dry_run:
                what = f"{target.lang}:{target.title}" if target else (cit.get("doi") or cit.get("url"))
                print(f"[dry-run] {label} -> {what}")
                continue
            if args.limit is not None and fetched >= args.limit:
                print(f"[limit] {label}: not attempted")
                continue
            r = snapshot_citation(cit, store, wiki=wiki, today=today, _cache=cache)
            if r.status == "pinned":
                fetched += 1
            if not r.ok:
                rc = 1
            _print_result(label, r)
    return rc


def cmd_verify(args, store: SnapshotStore) -> int:
    """--verify: offline quoted_span check over cards (all cards if none given)."""
    ids = args.verify or [p.stem for p in sorted(CARDS_DIR.glob("*.yaml"))]
    checked = failed = 0
    for card_id in ids:
        path, text = _load_card_text(card_id)
        for node in find_citation_nodes(text):
            span = node.data.get("quoted_span")
            if span is None:
                continue
            checked += 1
            sha = node.data.get("snapshot_sha256")
            if not sha or not store.has(sha):
                failed += 1
                print(f"FAIL {path.name}:{node.line + 1}: snapshot {sha!r} not in store")
                continue
            m = find_span(store.get_text(sha), span)
            if not m.found:
                failed += 1
                print(f"FAIL {path.name}:{node.line + 1}: span not found in {sha[:12]}…: {span[:80]!r}")
            elif m.mode == "loose":
                print(f"loose {path.name}:{node.line + 1}: matched after typographic folding")
    print(f"verified {checked - failed}/{checked} quoted spans")
    return 1 if failed else 0


def cmd_stats(store: SnapshotStore) -> int:
    n = len(store)
    bodies = sum(1 for m in store if store.has(m.sha256))
    print(json.dumps({
        "store": str(store.root),
        "snapshots_indexed": n,
        "bodies_present": bodies,
        "total_bytes": store.total_bytes(),
        "body_bytes": store.total_bytes(sidecars=False),
        "by_kind": _count_by(store, "source_kind"),
        "by_lang": _count_by(store, "lang"),
        "integrity_failures": store.verify_integrity(),
    }, indent=2))
    return 0


def _count_by(store: SnapshotStore, attr: str) -> dict:
    out: dict = {}
    for m in store:
        k = getattr(m, attr) or "null"
        out[k] = out.get(k, 0) + 1
    return dict(sorted(out.items()))


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--wikipedia", metavar="TITLE", help="snapshot the current revision of an article")
    g.add_argument("--oldid", type=int, help="snapshot a pinned Wikipedia revision")
    g.add_argument("--url", help="snapshot a web page")
    g.add_argument("--doi", help="resolve a DOI and snapshot the landing page")
    g.add_argument("--card", nargs="+", metavar="ID", help="snapshot every pinnable citation in card(s)")
    g.add_argument("--verify", nargs="*", metavar="ID", help="offline quoted_span verification")
    g.add_argument("--stats", action="store_true", help="store size and counts")
    g.add_argument("--rebuild-index", action="store_true", help="rebuild index.jsonl from sidecars")
    ap.add_argument("--lang", help="Wikipedia language code (default: en, or the one in the title suffix)")
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE_ROOT)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-archive", action="store_true",
                    help="never fall back to the Wayback Machine when the live host blocks us")
    ap.add_argument("--limit", type=int, default=None, help="max fetches (--card)")
    ap.add_argument("--today", type=date.fromisoformat, default=None, help="retrieved date override")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = SnapshotStore(args.store)
    today = args.today or date.today()
    if args.stats:
        return cmd_stats(store)
    if args.rebuild_index:
        print(f"indexed {store.rebuild_index()} snapshots")
        return 0
    if args.verify is not None:
        return cmd_verify(args, store)
    if args.card:
        return cmd_card(args, store, today)
    return cmd_single(args, store, today)


if __name__ == "__main__":
    sys.exit(main())
