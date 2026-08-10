"""Tests for the ledger's attribution addendum — ``divergence/attribution.py``.

Entirely offline: a small fixture DuckDB and hand-built records. Nothing here
touches the real registry or the real corpus.

What is load-bearing, and therefore tested:

* **the addendum never touches the registry.** Sealed records are immutable and
  the chain covers their content; the whole design rests on this being a
  separate file, so a test asserts the registry is byte-identical afterwards;
* **it is append-only.** A published attribution is not silently revised — a
  second build appends nothing for keys already on disk;
* **bindings are honest.** A binding is only claimed on a literal identifier, an
  exact quantity name, a tension kind the record actually cites, or a strong
  overlap with a recorded rupture signal. A weak paraphrase must NOT bind,
  because a false binding would let the Almanac claim corpus support that does
  not exist;
* **nothing is ever a shrug.** Every condition comes out with either a binding
  or a named class of series that could watch it — never neither.
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import pytest

from prime_radiant.divergence.attribution import (
    build_attributions,
    build_grounding_attributions,
    attribution_summary,
    classify_condition,
    load_attribution_corpus,
    load_attributions,
    write_attributions,
)

CARD = "machine:fixture-target"
OTHER = "machine:fixture-other"
TENSION = "tn:machine:fixture-target:abc123"
RUPTURE = "A statistically significant fall in accredited apprenticeship starts."


@pytest.fixture
def corpus_db(tmp_path: Path) -> Path:
    path = tmp_path / "fixture.duckdb"
    conn = duckdb.connect(str(path))
    conn.execute("CREATE TABLE cards (id VARCHAR, name VARCHAR, payload VARCHAR)")
    conn.execute(
        "CREATE TABLE prime_movers (id VARCHAR, var VARCHAR, machine_ids VARCHAR)"
    )
    conn.execute(
        """
        CREATE TABLE tensions (
          id VARCHAR, machines VARCHAR, kind VARCHAR, claim VARCHAR,
          rupture_signal VARCHAR, phase VARCHAR
        )
        """
    )
    payload = json.dumps(
        {
            "phase_snapshots": [
                {"state_variables": [{"name": "pluralism_index", "value": 0.4}]}
            ]
        }
    )
    conn.execute("INSERT INTO cards VALUES (?, 'Fixture Target', ?)", [CARD, payload])
    conn.execute("INSERT INTO cards VALUES (?, 'Fixture Other', ?)", [OTHER, payload])
    conn.execute(
        "INSERT INTO prime_movers VALUES ('pm:pluralism_index:decaying', "
        "'pluralism_index', ?)",
        [json.dumps([CARD])],
    )
    conn.execute(
        "INSERT INTO tensions VALUES (?, ?, 'legitimacy_debt', 'A claim.', ?, 'loading')",
        [TENSION, json.dumps([CARD]), RUPTURE],
    )
    conn.close()
    return path


@pytest.fixture
def corpus(corpus_db: Path):
    return load_attribution_corpus(corpus_db)


def record(*triggers, **overrides):
    fields = {
        "entry_id": "future:termination:fixture-target",
        "kind": "termination",
        "label": "The Ending Of The Fixture",
        "seq": 7,
        "target_card_id": CARD,
        "cited_card_ids": [CARD],
        "triggers": list(triggers),
        "source": {"brief_id": "brief:fixture", "grounding": "cite_markers"},
        "sealed_at": "2026-08-10T00:00:00+00:00",
    }
    fields.update(overrides)
    return fields


def trigger(signal, threshold="", vouched=None):
    return {"signal": signal, "threshold": threshold, "vouched_by": vouched}


# --------------------------------------------------------------------------- #
# Binding — only when it is honest                                             #
# --------------------------------------------------------------------------- #


def test_a_literal_tension_id_binds_to_that_tension(corpus) -> None:
    binding, watcher = classify_condition(TENSION, "rupturing", record(), corpus)
    assert watcher is None
    assert binding["kind"] == "tension"
    assert binding["ref"] == TENSION
    assert binding["method"] == "literal-id"


def test_a_named_quantity_binds_to_the_prime_mover_tracking_it(corpus) -> None:
    binding, watcher = classify_condition(
        "a precipitous drop in the pluralism_index", "below baseline", record(), corpus
    )
    assert watcher is None
    assert binding["kind"] == "prime_mover"
    assert binding["ref"] == "pm:pluralism_index:decaying"
    assert binding["detail"]["on_this_record"] is True


def test_a_hyphenated_quantity_name_still_matches(corpus) -> None:
    """Signals arrive written as prose; separators must not defeat the match."""
    binding, _ = classify_condition("a fall in pluralism-index", "", record(), corpus)
    assert binding is not None and binding["ref"] == "pm:pluralism_index:decaying"


def test_a_tension_kind_binds_through_a_card_the_record_cites(corpus) -> None:
    binding, watcher = classify_condition(
        "legitimacy_debt", "rupturing", record(), corpus
    )
    assert watcher is None
    assert binding["kind"] == "tension" and binding["method"] == "tension-kind"


def test_a_restated_rupture_signal_binds_to_its_tension(corpus) -> None:
    binding, watcher = classify_condition(RUPTURE.rstrip("."), "", record(), corpus)
    assert watcher is None
    assert binding["method"] == "rupture-signal-overlap"
    assert binding["detail"]["overlap"] >= 0.45


def test_a_weak_paraphrase_does_not_bind(corpus) -> None:
    """The floor exists so shared English cannot masquerade as corpus support."""
    binding, watcher = classify_condition(
        "A significant fall in the price of imported steel", "", record(), corpus
    )
    assert binding is None
    assert watcher is not None


def test_a_binding_is_never_claimed_through_a_card_the_record_does_not_cite(
    corpus,
) -> None:
    orphan = record(cited_card_ids=[], target_card_id=None)
    binding, watcher = classify_condition(RUPTURE, "", orphan, corpus)
    assert binding is None and watcher is not None


# --------------------------------------------------------------------------- #
# Watchers — a shopping list, never a shrug                                    #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    "signal,expected",
    [
        ("A Supreme Court ruling on algorithmic curation", "court and docket records"),
        ("The legislative repeal of a safe-harbour statute", "legislative and regulatory trackers"),
        ("Wet-bulb temperature thresholds sustained seasonally", "climate and environmental monitoring"),
        ("A sustained fall in interchange revenue", "financial market and corporate-filing data"),
        ("A major state rejects the ICANN root zone", "internet measurement and standards-body records"),
    ],
)
def test_external_observables_get_the_right_named_series_class(
    corpus, signal, expected
) -> None:
    binding, watcher = classify_condition(signal, "", record(), corpus)
    assert binding is None
    assert watcher["series_class"] == expected
    assert watcher["examples"], "a class with no example series is still a shrug"


def test_a_short_keyword_does_not_match_inside_a_longer_word(corpus) -> None:
    """'widespread deployment' once filed a condition under financial data
    because 'spread' appears inside 'widespread'."""
    _, watcher = classify_condition(
        "a privacy-preserving cryptography substrate", "widespread deployment",
        record(domain="economy"), corpus,
    )
    assert watcher["matched_on"] != "spread"


def test_the_signal_outweighs_the_threshold(corpus) -> None:
    """'massive balance sheet expansion' is financial even when its threshold
    mentions energy throughput."""
    _, watcher = classify_condition(
        "massive balance sheet expansion",
        "outpacing real-sector energy throughput",
        record(),
        corpus,
    )
    assert watcher["series_class"] == "financial market and corporate-filing data"


def test_every_condition_comes_out_with_a_binding_or_a_watcher(corpus) -> None:
    rows = build_attributions(
        [
            record(
                trigger("something entirely unclassifiable, blorp"),
                trigger(TENSION),
                trigger("A court ruling"),
            )
        ],
        corpus,
    )
    assert len(rows) == 3
    for row in rows:
        assert bool(row["binding"]) ^ bool(row["watcher"]), row["attribution_id"]


# --------------------------------------------------------------------------- #
# The addendum file                                                            #
# --------------------------------------------------------------------------- #


def test_every_row_names_the_record_it_came_from(corpus) -> None:
    rows = build_attributions([record(trigger("A court ruling"))], corpus)
    source = rows[0]["source_record"]
    assert source["entry_id"] == "future:termination:fixture-target"
    assert source["label"] == "The Ending Of The Fixture"
    assert source["seq"] == 7
    assert source["brief_id"] == "brief:fixture"


def test_vouched_conditions_are_skipped_by_default(corpus) -> None:
    rec = record(trigger("A court ruling", vouched="pm:x"), trigger("Another thing"))
    assert len(build_attributions([rec], corpus)) == 1
    assert len(build_attributions([rec], corpus, only_unvouched=False)) == 2


def test_writing_is_append_only(tmp_path: Path, corpus) -> None:
    path = tmp_path / "attributions.jsonl"
    rows = build_attributions([record(trigger("A court ruling"))], corpus)
    first = write_attributions(path, rows)
    assert first == {"appended": 1, "already_present": 0, "total": 1}

    before = path.read_bytes()
    again = write_attributions(path, rows)
    assert again["appended"] == 0
    assert path.read_bytes() == before, "an existing attribution was rewritten"


def test_a_new_record_appends_without_disturbing_the_old_rows(
    tmp_path: Path, corpus
) -> None:
    path = tmp_path / "attributions.jsonl"
    write_attributions(path, build_attributions([record(trigger("A court ruling"))], corpus))
    original = path.read_text()

    second = record(trigger("A tariff change"), entry_id="future:termination:second")
    write_attributions(path, build_attributions([second], corpus))

    assert path.read_text().startswith(original)
    assert len(load_attributions(path)) == 2


def test_the_addendum_does_not_touch_the_registry(tmp_path: Path, corpus) -> None:
    """The entire reason this is a sidecar: the chain covers sealed content."""
    registry = tmp_path / "registry.jsonl"
    registry.write_text(json.dumps(record(trigger("A court ruling"))) + "\n")
    before = registry.read_bytes()

    rows = build_attributions([json.loads(registry.read_text())], corpus)
    write_attributions(tmp_path / "attributions.jsonl", rows)

    assert registry.read_bytes() == before


# --------------------------------------------------------------------------- #
# Bare-id grounding                                                            #
# --------------------------------------------------------------------------- #


def test_a_bare_id_record_gets_its_citations_resolved(corpus) -> None:
    bare = record(source={"brief_id": "brief:fixture", "grounding": "bare_ids"})
    rows = build_grounding_attributions([bare], corpus)
    assert len(rows) == 1
    detail = rows[0]["binding"]["detail"]
    assert [c["id"] for c in detail["resolved_cards"]] == [CARD]
    assert detail["unresolved"] == []
    assert rows[0]["row_type"] == "grounding"


def test_records_with_strict_citations_get_no_grounding_row(corpus) -> None:
    assert build_grounding_attributions([record()], corpus) == []


# --------------------------------------------------------------------------- #
# Summary                                                                      #
# --------------------------------------------------------------------------- #


def test_the_summary_splits_bound_from_external(corpus) -> None:
    rows = build_attributions(
        [record(trigger(TENSION), trigger("A court ruling"))], corpus
    )
    summary = attribution_summary(rows)
    assert summary == {
        "total": 2,
        "bound": 1,
        "external": 1,
        "by_kind": {"tension": 1},
        "by_method": {"literal-id": 1},
        "by_watcher": {"court and docket records": 1},
    }
