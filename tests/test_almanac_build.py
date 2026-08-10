"""Tests for the Almanac build — ``scripts/build_almanac.py``.

Entirely offline against a fixture repo tree: a three-record chain built with
the real :mod:`prime_radiant.divergence.chain` helpers, plus minimal Atlas
exports. Nothing here reads ``data/ledger/registry.jsonl`` or the committed
site page.

What is load-bearing, and therefore tested:

* **Determinism.** The edition is the project's citable artifact; if it drifted
  between builds, the input manifest in its own colophon would be a lie. Two
  builds of the same bytes must be the same bytes.
* **Section presence and order.** The almanac's argument is its reading order.
  A section silently failing to render would leave a page that still looks
  fine.
* **A record appears in exactly one place.** Emergence belongs to the calendar,
  termination to the necrology. Double-listing would inflate every count on the
  page, and the counts are the only thing this edition asks to be judged on.
* **The chain gate.** A page built on a registry that does not verify is worse
  than no page, so the build must refuse rather than degrade.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts import build_almanac as ba  # noqa: E402

from prime_radiant.divergence.chain import append_record  # noqa: E402

CARD_PARENT = "machine:fixture-parent-1900"
CARD_TARGET = "machine:fixture-target-2010"
CARD_OTHER = "machine:fixture-other-1850"

EMERGENCE_ID = "future:near:fixture-commons"
TERMINATION_ID = "future:termination:fixture-target-2010"
HOLDOUT_ID = "holdout:pf-fixture-2030"

#: One of the traces the page quotes. Reusing the real id keeps the fixture
#: exercising the same lookup path the committed build does.
TRACE_ID = "407bcc9e18bc40e98d7806d1ad36c72b"


# --------------------------------------------------------------------------- #
# Fixture repo tree                                                            #
# --------------------------------------------------------------------------- #


def _holdout() -> dict[str, Any]:
    return {
        "entry_id": HOLDOUT_ID,
        "kind": "prediction",
        "sealed_at": "2026-08-08T23:40:10.205897+00:00",
        "content_hash": "0" * 64,
        "status": "published",
        "armed_fraction": None,
        "publish_threshold": 0.8,
        "shape": "dated",
        "vault_rule": "not_applicable:dated",
        "text": "With what probability will the fixture hold by 2030? [EXTRAP]",
        "trigger_conditions": [],
        "tolerance_bands": [
            {"metric": "fixture_share", "relation": ">", "value": 0.5, "unit": "fraction"}
        ],
        "resolution_criteria": ["A fixture machine exists with `canon_flag=[EXTRAP]`."],
        "window": None,
        "probability": 0.4,
        "horizon_year": 2030,
        "review_date": "2030-12-31",
        "corpus_manifest_hash": None,
        "cited_card_ids": [],
        "sidecar": {},
        "source": {
            "file": "research/07-foresight-methodology/fixture/findings.md",
            "lines": [10, 20],
            "kind": "research_findings",
        },
        "supersedes": None,
        "notes": "Fixture holdout.",
    }


def _emergence() -> dict[str, Any]:
    return {
        "entry_id": EMERGENCE_ID,
        "kind": "emergence",
        "sealed_at": "2026-08-10T06:54:30.506822+00:00",
        "content_hash": "1" * 64,
        "status": "published",
        "armed_fraction": 0.0,
        "publish_threshold": 0.8,
        "shape": "dated",
        "vault_rule": "not_applicable:dated",
        "head": "prophecy",
        "register": "seldon",
        "grammar_id": "causal_chain@v1",
        "atlas_view": f"/atlas/?y=2040&sel={CARD_PARENT}",
        "corpus_manifest_hash": "a" * 64,
        "text": (
            "The **fixture commons** forms once [cite_machine:" + CARD_PARENT + "] "
            "exhausts its `fixture_load` bound."
        ),
        "claim": "By 2050 the fixture commons meters its own substrate.",
        "discriminator": "Metering shifts from private keys to protocol credit.",
        "label": "The Fixture Commons",
        "domain": "tech",
        "formed_on": [CARD_PARENT, CARD_OTHER],
        "triggers": [
            {
                "armed": False,
                "signal": "fixture_load",
                "threshold": "20",
                "vouched_by": "prime_mover:pm:fixture_load:compounding",
            },
            {
                "armed": False,
                "signal": "A regulatory classification appears",
                "threshold": "occurrence",
                "vouched_by": None,
            },
        ],
        "trigger_conditions": [],
        "tolerance_bands": [],
        "resolution_criteria": [],
        "window": {"opens_by": 2035, "closes_by": 2050},
        "probability": 0.65,
        "horizon_year": 2040,
        "review_date": "2050-12-31",
        "cited_card_ids": [CARD_PARENT],
        "mode": None,
        "target_card_id": None,
        "successor_hint": None,
        "sidecar": {
            "prime_movers": [
                {
                    "id": "pm:fixture_load:compounding",
                    "integrable": True,
                    "confidence": 0.5,
                    "doubling_estimate": 5.4,
                    "limit_estimate": 20.0,
                    "machine_ids": [CARD_PARENT, CARD_OTHER],
                }
            ],
            "tensions": [
                {
                    "id": "tn:" + CARD_PARENT + ":aaaa1111",
                    "phase": "loading",
                    "kind": "legitimacy_debt",
                    "claim": "The fixture parent claims openness while holding the keys.",
                    "rupture_signal": "A receive-only federation hook ships.",
                    "machines": [CARD_PARENT, CARD_OTHER],
                }
            ],
            "publication": {
                "notice": (
                    "── WATCHLIST, NOT A PREDICTION ──\n"
                    "Armed fraction 0.00 is below the publication threshold 0.80."
                ),
                "published": False,
            },
        },
        "source": {
            "band": "near",
            "grounding": "cite_markers",
            "brief_id": "brief:DM:fixture_load:compounding",
            "trace_id": TRACE_ID,
        },
        "supersedes": None,
        "notes": "Fixture slate, near band.",
    }


def _termination() -> dict[str, Any]:
    return {
        "entry_id": TERMINATION_ID,
        "kind": "termination",
        "sealed_at": "2026-08-10T07:49:49.252059+00:00",
        "content_hash": "2" * 64,
        "status": "published",
        "armed_fraction": 0.0,
        "publish_threshold": 0.8,
        "shape": "dated",
        "vault_rule": "not_applicable:dated",
        "head": "prophecy",
        "register": "seldon",
        "grammar_id": "causal_chain@v1",
        "atlas_view": f"/atlas/?y=2030&sel={CARD_TARGET}",
        "corpus_manifest_hash": "a" * 64,
        "text": f"The fixture target [cite_machine:{CARD_TARGET}] is absorbed by its substrate.",
        "claim": "By 2038 the fixture target is a brand rather than a machine.",
        "discriminator": "Valuation shifts from R&D to utility.",
        "label": "The succession of the fixture target",
        "domain": None,
        "formed_on": [],
        "triggers": [
            {"armed": False, "signal": "Substrate consolidation", "threshold": "occurrence",
             "vouched_by": None}
        ],
        "trigger_conditions": [],
        "tolerance_bands": [],
        "resolution_criteria": [],
        "window": {"opens_by": 2030, "closes_by": 2038},
        "probability": 0.72,
        "horizon_year": 2030,
        "review_date": "2038-12-31",
        "cited_card_ids": [CARD_TARGET],
        "mode": "succession",
        "target_card_id": CARD_TARGET,
        "successor_hint": CARD_PARENT,
        "sidecar": {
            "prime_movers": [],
            "tensions": [],
            "publication": {"notice": "── WATCHLIST, NOT A PREDICTION ──", "published": False},
        },
        "source": {"band": "termination", "grounding": "bare_ids", "brief_id": None},
        "supersedes": None,
        "notes": "Fixture slate, termination band.",
    }


@pytest.fixture
def fixture_root(tmp_path: Path) -> Path:
    """A repo tree with every input ``build_almanac`` reads, and nothing else."""
    root = tmp_path / "repo"
    (root / "data" / "ledger").mkdir(parents=True)
    (root / "data" / "08_reporting" / "traces").mkdir(parents=True)
    (root / "site" / "atlas" / "data").mkdir(parents=True)
    (root / "site" / "phase-1" / "cards").mkdir(parents=True)

    registry = root / "data" / "ledger" / "registry.jsonl"
    registry.touch()
    for payload in (_holdout(), _emergence(), _termination()):
        append_record(registry, payload)

    atlas = root / "site" / "atlas" / "data"
    _write(
        atlas / "meta.json",
        {
            "corpus_cards": 3,
            "counts": {"machines": 3, "tensions": 4, "movers": 2, "briefs": 3},
            "generated": "2026-08-10",
            "manifest_hash": "b" * 64,
            "year_max": 2526,
            "year_min": -3000,
        },
    )
    _write(
        atlas / "briefs.json",
        [
            {
                "id": f"brief:{era}:fixture_load:compounding",
                "era": era,
                "rank": rank,
                "armed": 0.0,
                "movers": ["fixture_load"],
                "question": f"In the {era} era, fixture_load is compounding.",
                "tension_claims": ["The fixture parent claims openness."],
            }
            for era, rank in (("MM", 1), ("DM", 2), ("LM", 3))
        ],
    )
    _write(
        atlas / "movers.json",
        [
            {
                "var": "fixture_load",
                "cls": "compounding",
                "conf": 0.5,
                "integrable": True,
                "machines": [CARD_PARENT, CARD_OTHER],
            },
            {
                "var": "fixture_decay",
                "cls": "decaying",
                "conf": 0.3,
                "integrable": False,
                "machines": [CARD_TARGET],
            },
        ],
    )
    _write(
        atlas / "tensions.json",
        [
            {"card": CARD_PARENT, "phase": phase, "kind": "legitimacy_debt",
             "claim": f"A {phase} fixture contradiction.", "counterparty": CARD_OTHER,
             "signal": "A signal."}
            for phase in ("loading", "rupturing", "latent", "resolved")
        ],
    )
    _write(
        atlas / "machines.json",
        [
            {"id": CARD_PARENT, "name": "Fixture Parent (1900)", "line": "a parent"},
            {"id": CARD_TARGET, "name": "Fixture Target (2010)", "line": "a target"},
            {"id": CARD_OTHER, "name": "Fixture Other (1850)", "line": "another"},
        ],
    )

    reporting = root / "data" / "08_reporting"
    _write(
        reporting / "salience_atlas_series.json",
        [
            {
                "var": "salience:wikipedia_pageviews",
                "machine": CARD_TARGET,
                "points": [[2015, 100.0, 0.4], [2020, 200.0, 0.8], [2026, 50.0, 0.2]],
            }
        ],
    )
    _write(reporting / "salience_manifest.json", {"coverage_of_corpus": 0.05})

    trace = reporting / "traces" / f"{TRACE_ID}.jsonl"
    trace.write_text(
        "\n".join(
            json.dumps(row)
            for row in (
                {
                    "record": "meta",
                    "trace_id": TRACE_ID,
                    "head": "prophecy",
                    "question": "What does the fixture trend suggest?",
                    "model": "@cf/google/gemma-4-26b-a4b-it",
                },
                {
                    "record": "assistant",
                    "turn": 2,
                    "content": (
                        f"If `fixture_load` reaches its bound, [cite_machine:{CARD_PARENT}] "
                        "undergoes a categorical phase transition.\n\nPROPHECY SIDECAR\n"
                        '```json\n{"trigger_conditions": []}\n```'
                    ),
                },
            )
        )
        + "\n",
        encoding="utf-8",
    )

    (root / "site" / "phase-1" / "cards" / "fixture-parent-1900.html").write_text(
        "<html></html>", encoding="utf-8"
    )
    return root


def _write(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, indent=1), encoding="utf-8")


# --------------------------------------------------------------------------- #
# Tests                                                                        #
# --------------------------------------------------------------------------- #


def test_build_is_deterministic(fixture_root: Path) -> None:
    """Same inputs, same bytes — the colophon's manifest depends on it."""
    assert ba.build(fixture_root) == ba.build(fixture_root)


def test_every_section_renders_in_reading_order(fixture_root: Path) -> None:
    """The tour leads; the instrument is an appendix.

    The first edition opened on ``0 of N conditions armed``, which is correct
    and is not a finding — every window in the book opens in the future, so
    nothing has had the chance to come true. The reading order now walks the
    predicted machines first and keeps the armed-fraction reading at the back,
    where it will matter at review time.
    """
    page = ba.build(fixture_root)
    order = [
        "calendar",   # I   — what arrives
        "lineages",   # II  — the descents
        "necrology",  # III — what ends
        "record",     # IV  — the original holdouts
        "appendix",   # A   — the instrument (position + watchlist live inside)
        "colophon",   # B
    ]
    positions = [page.index(f'id="{anchor}"') for anchor in order]
    assert positions == sorted(positions), "sections must render in the almanac's order"
    for numeral in ("§&#8202;I", "§&#8202;II", "§&#8202;III", "§&#8202;IV", "§&#8202;A", "§&#8202;B"):
        assert numeral in page

    # The instrumentation is inside the appendix, not ahead of the tour.
    assert page.index('id="appendix"') < page.index('id="position"')
    assert page.index('id="appendix"') < page.index('id="watchlist"')
    assert page.index('id="calendar"') < page.index('id="position"')


def test_the_armed_zero_is_not_the_hero(fixture_root: Path) -> None:
    """"0 of N" may appear in the appendix, in context — never as the lede."""
    page = ba.build(fixture_root)
    # The hero's own markup, not everything before it: the <style> block sits
    # above and legitimately explains where the old figure went.
    hero = page[page.index('<section class="alm-hero">') : page.index('id="calendar"')]
    assert "alm-thesis__figure" not in hero, "the armed-fraction hero figure is gone"
    assert "armed" not in hero.lower(), "the hero must not lead on the armed count"
    # and it does still appear, in the appendix, in context
    assert "armed" in page[page.index('id="appendix"') :].lower()


def test_record_appears_in_exactly_one_section(fixture_root: Path) -> None:
    """Emergence belongs to the calendar, termination to the necrology.

    Listing one in both would double every count the edition prints.
    """
    page = ba.build(fixture_root)
    calendar = _slice(page, "calendar", "necrology")
    necrology = _slice(page, "necrology", "record")

    assert page.count(f'id="{EMERGENCE_ID}"') == 1
    assert page.count(f'id="{TERMINATION_ID}"') == 1
    assert f'id="{EMERGENCE_ID}"' in calendar
    assert f'id="{EMERGENCE_ID}"' not in necrology
    assert f'id="{TERMINATION_ID}"' in necrology
    assert f'id="{TERMINATION_ID}"' not in calendar


def test_watchlist_counts_conditions_not_records(fixture_root: Path) -> None:
    """Three sealed triggers, none armed — the page's headline figure."""
    alm = ba.load(fixture_root)
    census = ba.trigger_census(alm)
    assert census == {
        "total": 3,
        "vouched": 1,
        "armed": 0,
        "unvouched": 2,
        "by_mover": census["by_mover"],
        "by_tension": census["by_tension"],
    }
    assert set(census["by_mover"]) == {"prime_mover:pm:fixture_load:compounding"}
    assert census["by_tension"] == {}


def test_provenance_is_line_style(fixture_root: Path) -> None:
    """Grounding grade reaches the page as a class, not as a colour."""
    page = ba.build(fixture_root)
    assert "alm-entry--strict" in page  # the emergence cited strict markers
    assert "alm-entry--bare" in page  # the termination cited bare ids
    assert "alm-entry--holdout" in page  # the transcribed prediction


def test_card_links_only_where_a_page_exists(fixture_root: Path) -> None:
    page = ba.build(fixture_root)
    assert "/phase-1/cards/fixture-parent-1900.html" in page
    assert "/phase-1/cards/fixture-target-2010.html" not in page
    assert "alm-cardref--nopage" in page


def test_quoted_trace_is_named(fixture_root: Path) -> None:
    """A pull-quote without its trace id is an anecdote."""
    page = ba.build(fixture_root)
    assert TRACE_ID in page
    assert "categorical phase transition" in page


def test_colophon_declares_what_is_missing(fixture_root: Path) -> None:
    page = ba.build(fixture_root)
    for phrase in ("No scores.", "No verdicts.", "No predecessor.", "pre-tournament"):
        assert phrase in page


def test_build_refuses_a_broken_chain(fixture_root: Path) -> None:
    """The page's only claim is that these records have not moved."""
    registry = fixture_root / ba.REGISTRY
    lines = registry.read_text(encoding="utf-8").splitlines()
    tampered = json.loads(lines[1])
    tampered["claim"] = "something else entirely"
    lines[1] = json.dumps(tampered)
    registry.write_text("\n".join(lines) + "\n", encoding="utf-8")

    with pytest.raises(SystemExit, match="chain does not verify"):
        ba.build(fixture_root)


def test_check_mode_detects_drift(fixture_root: Path, tmp_path: Path) -> None:
    out = tmp_path / "almanac.html"
    assert ba.main(["--root", str(fixture_root), "--out", str(out)]) == 0
    assert ba.main(["--root", str(fixture_root), "--out", str(out), "--check"]) == 0
    out.write_text("stale", encoding="utf-8")
    assert ba.main(["--root", str(fixture_root), "--out", str(out), "--check"]) == 1


def test_the_ephemeris_stays_a_chart_at_necrology_scale() -> None:
    """The full necrology puts 200-plus death windows below the axis.

    Nearly all of them overlap in 2030–2100, so the greedy packer returns one
    lane per record. At the original fixed 5px pitch that drew a 1,200px wall —
    a chart that has stopped being a chart. The pitch now adapts against a
    declared maximum height.
    """
    dense = [
        {
            "entry_id": f"future:termination:dense-{i}",
            "window": {"opens_by": 2030 + (i % 5), "closes_by": 2060 + (i % 7)},
        }
        for i in range(240)
    ]
    svg = ba.ephemeris(None, above=[], below=dense, label="dense")  # type: ignore[arg-type]
    height = float(re.search(r'viewBox="0 0 \d+ (\d+(?:\.\d+)?)"', svg).group(1))
    assert height <= 400, f"the ephemeris grew to {height}px — it is a wall, not a chart"

    # every window is still drawn: shrinking the pitch must not drop records
    assert svg.count("<line") >= len(dense)

    # and the sparse case is untouched — small slates keep the readable pitch
    sparse = dense[:12]
    small = ba.ephemeris(None, above=[], below=sparse, label="sparse")  # type: ignore[arg-type]
    assert 'stroke-width="2.0"' in small, "a sparse ephemeris keeps its full-weight bars"


def _slice(page: str, start_anchor: str, end_anchor: str) -> str:
    return page[page.index(f'id="{start_anchor}"') : page.index(f'id="{end_anchor}"')]
