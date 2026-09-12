"""`scripts/pin_wikipedia_citations.py` and `scripts/snapshot_sources.py`.

Everything here runs against the stub MediaWiki session from ``conftest`` —
no network. The dry-run path must not fetch or write at all; the live path
must rewrite only citation lines, dedupe fetches per distinct article, and
leave every touched card validating as ``Machine(**yaml)``.
"""

from __future__ import annotations

import sys
import warnings
from datetime import date
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import pin_wikipedia_citations as pin  # noqa: E402
import snapshot_sources as snap  # noqa: E402

from prime_radiant import Machine, MachineCardWarning  # noqa: E402
from prime_radiant.provenance.yaml_edit import find_citation_nodes, only_added_keys  # noqa: E402

TODAY = date(2026, 9, 9)


def _cards(cards_dir: Path) -> list[Path]:
    return sorted(cards_dir.glob("*.yaml"))


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_dry_run_plans_without_fetching_or_writing(cards_dir, store, stub_session):
    before = {p: p.read_text(encoding="utf-8") for p in _cards(cards_dir)}
    report = pin.run(_cards(cards_dir), store, wiki=None, today=TODAY, dry_run=True)

    assert report["dry_run"] is True
    assert stub_session.calls == []                      # no network at all
    assert report["cards_rewritten"] == []
    assert all(p.read_text(encoding="utf-8") == t for p, t in before.items())
    assert len(store) == 0
    # 6 wiki_path citations across the two fixtures, 3 distinct articles
    assert report["citations_pinned"] == 6
    assert report["distinct_targets"] == 3
    assert set(report["targets"]) == {
        "en:Religious Society of Friends",
        "en:American Friends Service Committee",
        "en:Napoleonic Code",
    }


def test_backfill_writes_pins_and_dedupes_fetches(cards_dir, store, wiki, stub_session):
    paths = _cards(cards_dir)
    before = {p: _load(p) for p in paths}

    report = pin.run(paths, store, wiki=wiki, today=TODAY, dry_run=False)

    assert report["write_failures"] == []
    assert report["citations_pinned"] == 6
    assert sorted(report["cards_rewritten"]) == ["napoleonic-code-1804.yaml", "quaker-society-1648.yaml"]
    # one API call per distinct article, not per citation
    assert len(stub_session.calls) == 3
    assert len(store) == 3          # one snapshot per distinct article

    for p in paths:
        after = _load(p)
        assert only_added_keys(before[p], after) == []
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", MachineCardWarning)
            Machine(**after)
        for node in find_citation_nodes(p.read_text(encoding="utf-8")):
            if not node.data.get("wiki_path"):
                continue
            assert node.data["retrieved"] == "2026-09-09"
            assert len(node.data["snapshot_sha256"]) == 64
            assert int(node.data["oldid"]) > 0
            assert node.data["url"].startswith("https://en.wikipedia.org/wiki/")


def test_backfill_is_idempotent(cards_dir, store, wiki):
    paths = _cards(cards_dir)
    pin.run(paths, store, wiki=wiki, today=TODAY, dry_run=False)
    texts = {p: p.read_text(encoding="utf-8") for p in paths}

    second = pin.run(paths, store, wiki=wiki, today=TODAY, dry_run=False)

    assert second["citations_pinned"] == 0
    assert second["cards_rewritten"] == []
    assert sum(v["already"] for v in second["cards"].values()) == 6
    assert all(p.read_text(encoding="utf-8") == t for p, t in texts.items())


def test_limit_caps_distinct_fetches(cards_dir, store, wiki, stub_session):
    report = pin.run(_cards(cards_dir), store, wiki=wiki, today=TODAY, dry_run=False, limit=1)
    assert len(stub_session.calls) == 1
    assert report["not_attempted"] >= 1
    assert report["citations_pinned"] >= 1


def test_ambiguous_and_non_wikipedia_citations_are_skipped(tmp_path, store, wiki):
    card = tmp_path / "aggregate.yaml"
    card.write_text(
        "sources:\n"
        "- author: Wikipedia\n"
        "  work: Suez Canal / Panama Canal\n"
        "- author: Wikipedia contributors\n"
        "  work: Mercury\n"
        "- author: Wikipedia\n"
        "  work: No Such Page At All\n"
        "- author: Braudel\n"
        "  work: The Mediterranean\n",
        encoding="utf-8",
    )
    report = pin.run([card], store, wiki=wiki, today=TODAY, dry_run=False)

    reasons = [s["reason"] for s in report["skipped"]]
    assert any("ambiguous" in r for r in reasons)          # the "A / B" aggregate
    assert any(r.startswith("disambiguation") for r in reasons)
    assert any(r.startswith("missing") for r in reasons)
    assert len(report["skipped"]) == 3                     # Braudel is not even considered
    assert report["citations_pinned"] == 0
    assert card.read_text(encoding="utf-8").count("snapshot_sha256") == 0


def test_write_is_abandoned_when_validation_fails(cards_dir, store, wiki, monkeypatch):
    monkeypatch.setattr(pin, "_validate", lambda text: "ValueError: boom")
    paths = _cards(cards_dir)
    before = {p: p.read_text(encoding="utf-8") for p in paths}

    report = pin.run(paths, store, wiki=wiki, today=TODAY, dry_run=False)

    assert len(report["write_failures"]) == 2
    assert report["cards_rewritten"] == []
    assert all(p.read_text(encoding="utf-8") == t for p, t in before.items())


def test_main_dry_run_writes_a_report(cards_dir, tmp_path, capsys):
    rc = snap_rc = pin.main([
        "--dry-run", "--cards-dir", str(cards_dir),
        "--store", str(tmp_path / "store"), "--report", str(tmp_path / "r.json"),
    ])
    assert rc == snap_rc == 0
    assert "DRY-RUN citations pinned: 6" in capsys.readouterr().out
    assert yaml.safe_load((tmp_path / "r.json").read_text(encoding="utf-8"))["distinct_targets"] == 3


# --------------------------------------------------------------------------- #
# snapshot_sources.py                                                          #
# --------------------------------------------------------------------------- #


def _card_with_span(cards_dir, store, sha, span):
    """A minimal sources-only card carrying one quoted_span citation."""
    p = cards_dir / "spanned.yaml"
    p.write_text(
        "sources:\n"
        "- author: Wikipedia\n"
        "  work: Widget society\n"
        f'  snapshot_sha256: "{sha}"\n'
        f'  quoted_span: "{span}"\n',
        encoding="utf-8",
    )
    return p


def test_snapshot_sources_verify_is_offline(cards_dir, store, wiki, monkeypatch, capsys):
    pin.run(_cards(cards_dir), store, wiki=wiki, today=TODAY, dry_run=False)
    sha = next(iter(store.index()))
    span = "were first described in 1652 by George Fox."
    assert span in store.get_text(sha)
    _card_with_span(cards_dir, store, sha, span)

    monkeypatch.setattr(snap, "CARDS_DIR", cards_dir)
    args = snap.build_parser().parse_args(["--verify", "spanned", "--store", str(store.root)])
    assert snap.cmd_verify(args, store) == 0
    assert "verified 1/1 quoted spans" in capsys.readouterr().out


def test_snapshot_sources_verify_fails_on_a_missing_span(cards_dir, store, wiki, monkeypatch, capsys):
    pin.run(_cards(cards_dir), store, wiki=wiki, today=TODAY, dry_run=False)
    sha = next(iter(store.index()))
    _card_with_span(cards_dir, store, sha, "a sentence that is simply not there")

    monkeypatch.setattr(snap, "CARDS_DIR", cards_dir)
    args = snap.build_parser().parse_args(["--verify", "spanned", "--store", str(store.root)])
    assert snap.cmd_verify(args, store) == 1
    assert "not found verbatim in its snapshot" in capsys.readouterr().out


def test_snapshot_sources_verify_says_when_a_span_straddles_a_line_break(
    cards_dir, store, monkeypatch, capsys
):
    """A1: the author must be able to tell 'move the span' from 'your quote is
    invented'. The snapshot is one block element per line, so a span copied
    across what reads as one sentence in a browser can cross two of them."""
    body = ("The society grew to about 60,000 members by 1680.\n"
            "History\n"
            "It declined sharply in the following century.\n")
    meta = store.put(body, {"url": "u", "resolved_url": "u", "retrieved": "2026-09-10",
                            "fetch_status": 200, "content_type": "text/html"})
    _card_with_span(cards_dir, store, meta.sha256,
                    "The society grew to about 60,000 members by 1680. "
                    "It declined sharply in the following century.")

    monkeypatch.setattr(snap, "CARDS_DIR", cards_dir)
    args = snap.build_parser().parse_args(["--verify", "spanned", "--store", str(store.root)])
    assert snap.cmd_verify(args, store) == 1
    out = capsys.readouterr().out
    assert "span crosses a snapshot line break" in out
    assert "not found verbatim" not in out


def test_snapshot_sources_verify_fails_when_snapshot_absent(cards_dir, store, monkeypatch, capsys):
    _card_with_span(cards_dir, store, "d" * 64, "anything at all")
    monkeypatch.setattr(snap, "CARDS_DIR", cards_dir)
    args = snap.build_parser().parse_args(["--verify", "spanned", "--store", str(store.root)])
    assert snap.cmd_verify(args, store) == 1
    assert "not in store" in capsys.readouterr().out


def test_snapshot_sources_stats_and_rebuild(store, wiki, cards_dir, capsys):
    pin.run(_cards(cards_dir), store, wiki=wiki, today=TODAY, dry_run=False)
    assert snap.cmd_stats(store) == 0
    out = capsys.readouterr().out
    assert '"snapshots_indexed": 3' in out and '"integrity_failures": []' in out
    store.index_path.unlink()
    assert snap.SnapshotStore(store.root).rebuild_index() == 3


@pytest.mark.parametrize("argv,expected", [
    (["--wikipedia", "Widget society", "--dry-run"], "would fetch current revision of en:Widget society"),
    (["--oldid", "4242", "--dry-run"], "would fetch en:oldid=4242"),
    (["--url", "https://example.org/x", "--dry-run"], "would fetch https://example.org/x"),
])
def test_snapshot_sources_dry_run_touches_nothing(argv, expected, tmp_path, capsys):
    assert snap.main(argv + ["--store", str(tmp_path / "s")]) == 0
    assert expected in capsys.readouterr().out
    assert not (tmp_path / "s").exists()
