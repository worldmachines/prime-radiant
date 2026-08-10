"""Tests for the future slate — ``divergence/future.py`` + ``generate_future_slate.py``.

Entirely offline: temporary registries, a five-card fixture DuckDB, and a fake
``ask_fn`` standing in for the live prophecy head. Nothing here touches
Cloudflare, the real corpus, or ``data/ledger/registry.jsonl``.

What is actually load-bearing, and therefore tested:

* the sealed record carries the Atlas contract's field names **verbatim** — a
  parallel exporter reads them, so a rename is a silent integration break;
* the hash chain still verifies with the additive fields present, and a record
  sealed before they existed still parses;
* the quality gate rejects each specific way a slate record can be unjudgeable,
  and the reasons are separable (one bad field, one failure);
* a re-run costs nothing — the cache replays completed runs and sealing is
  idempotent, which is what makes a 65-call batch survive a token wall.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import duckdb
import pytest

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts import generate_future_slate as gfs  # noqa: E402

from prime_radiant.divergence import future as fut  # noqa: E402
from prime_radiant.divergence.chain import load_records, verify_chain  # noqa: E402
from prime_radiant.divergence.register import (  # noqa: E402
    SealedRecord,
    load_sealed,
    seal,
)

# --------------------------------------------------------------------------- #
# Fixtures                                                                     #
# --------------------------------------------------------------------------- #

CARD_A = "machine:fixture-parent-a"
CARD_B = "machine:fixture-parent-b"
CARD_C = "machine:fixture-target-c"


@pytest.fixture
def corpus_db(tmp_path: Path) -> Path:
    """A five-row corpus: enough for parent resolution and tension rendering."""
    path = tmp_path / "fixture.duckdb"
    conn = duckdb.connect(str(path))
    conn.execute(
        """
        CREATE TABLE cards (
          id VARCHAR, name VARCHAR, description VARCHAR,
          parent_machine VARCHAR, phase_in_parent VARCHAR,
          t_active_start INTEGER, currency_index FLOAT,
          is_currently_active BOOLEAN, t_emerge INTEGER
        )
        """
    )
    conn.execute("CREATE TABLE nodes (uri VARCHAR)")
    conn.execute(
        """
        CREATE TABLE tensions (
          id VARCHAR, kind VARCHAR, phase VARCHAR, claim VARCHAR,
          rupture_signal VARCHAR, machines VARCHAR
        )
        """
    )
    # The necrology reads these two: briefs for provenance, edges for the rank.
    conn.execute(
        """
        CREATE TABLE briefs (
          id VARCHAR, era_phase VARCHAR, rank INTEGER, tensions VARCHAR
        )
        """
    )
    conn.execute("CREATE TABLE edges (src VARCHAR, dst VARCHAR)")
    for card_id, name in ((CARD_A, "Parent A"), (CARD_B, "Parent B"), (CARD_C, "Target C")):
        conn.execute(
            "INSERT INTO cards VALUES (?, ?, ?, 'LM', 'dawn', 2001, 1.0, TRUE, 2000)",
            [card_id, name, f"{name} description."],
        )
        conn.execute("INSERT INTO nodes VALUES (?)", [card_id])
    conn.execute(
        "INSERT INTO tensions VALUES ('tn:fixture:1', 'legitimacy_debt', 'loading', "
        "'A claim.', 'A rupture signal.', ?)",
        [json.dumps([CARD_A])],
    )
    conn.execute(
        "INSERT INTO briefs VALUES ('brief:LM:fixture_var:compounding', 'LM:dawn', 1, ?)",
        [json.dumps([f"tn:{CARD_A}:abc123"])],
    )
    conn.execute("INSERT INTO edges VALUES (?, ?)", [CARD_A, CARD_B])
    conn.close()
    return path


@pytest.fixture
def corpus(corpus_db: Path) -> gfs.Corpus:
    return gfs.load_corpus(corpus_db)


@pytest.fixture
def registry(tmp_path: Path) -> Path:
    return tmp_path / "registry.jsonl"


def make_emergence(**overrides):
    fields = dict(
        entry_id="future:near:fixture-machine",
        label="Fixture Commons",
        text="P" * 200,
        domain="tech",
        formed_on=[CARD_A, CARD_B],
        opens_by=2040,
        closes_by=2055,
        band="near",
        claim="By 2055 a thing exists that does not exist now.",
        discriminator="Whether the cost curve moves only for the new machine.",
        cited_card_ids=[CARD_A],
        probability=0.4,
        atlas_view="/atlas/?y=2040",
    )
    fields.update(overrides)
    return fut.emergence_entry(**fields)


def make_termination(**overrides):
    fields = dict(
        entry_id="future:termination:fixture-target",
        target_card_id=CARD_C,
        label="The Sublimation Of C",
        text="An ending, stated at length. " * 8,
        mode="sublimation",
        opens_by=2050,
        closes_by=2090,
        successor_hint="Something quieter takes the function.",
        claim="By 2090 nobody names it as a machine any more.",
        discriminator="Whether anyone still budgets for it as a line item.",
        cited_card_ids=[CARD_C],
    )
    fields.update(overrides)
    return fut.termination_entry(**fields)


# --------------------------------------------------------------------------- #
# Schema round-trip                                                            #
# --------------------------------------------------------------------------- #


ATLAS_EMERGENCE_FIELDS = (
    "kind",
    "label",
    "window",
    "domain",
    "formed_on",
    "triggers",
    "armed_fraction",
    "probability",
    "claim",
    "discriminator",
    "atlas_view",
)

ATLAS_TERMINATION_FIELDS = (
    "kind",
    "target_card_id",
    "window",
    "mode",
    "successor_hint",
    "triggers",
    "claim",
    "discriminator",
)


def test_emergence_seals_with_the_atlas_contract_fields(registry: Path) -> None:
    record = seal(make_emergence(), registry_path=registry)
    raw = load_records(registry)[0]
    for field in ATLAS_EMERGENCE_FIELDS:
        assert field in raw, f"the Atlas exporter reads {field!r} off registry.jsonl"
    assert raw["kind"] == "emergence"
    assert raw["window"]["opens_by"] == 2040
    assert raw["window"]["closes_by"] == 2055
    assert raw["formed_on"] == [CARD_A, CARD_B]
    assert record.review_date == "2055-12-31"


def test_termination_seals_with_the_atlas_contract_fields(registry: Path) -> None:
    seal(make_termination(), registry_path=registry)
    raw = load_records(registry)[0]
    for field in ATLAS_TERMINATION_FIELDS:
        assert field in raw, f"the Atlas exporter reads {field!r} off registry.jsonl"
    assert raw["kind"] == "termination"
    assert raw["target_card_id"] == CARD_C
    assert raw["mode"] == "sublimation"
    assert raw["successor_hint"]


def test_round_trip_through_sealed_record(registry: Path) -> None:
    seal(make_emergence(), registry_path=registry)
    seal(make_termination(), registry_path=registry)
    records = load_sealed(registry)
    assert [r.kind for r in records] == ["emergence", "termination"]
    assert records[0].label == "Fixture Commons"
    assert records[1].mode == "sublimation"
    assert fut.load_slate(registry) == records


def test_slate_records_seal_dated_and_therefore_publish(registry: Path) -> None:
    """§15.2: a dated entry has no vault input; it publishes on its review date.

    The slate's claim *is* its window, so vaulting it on an armed fraction it
    cannot have in 2026 would bury the project's central output by arithmetic.
    """
    record = seal(make_emergence(), registry_path=registry)
    assert record.shape == "dated"
    assert record.status == "published"
    assert record.vault_rule == "not_applicable:dated"


def test_a_record_sealed_before_these_fields_existed_still_parses() -> None:
    legacy = {
        "seq": 1,
        "prev_hash": "0" * 64,
        "record_hash": "x" * 64,
        "entry_id": "holdout:p1",
        "kind": "prediction",
        "sealed_at": "2026-08-08T00:00:00+00:00",
        "content_hash": "y" * 64,
        "status": "published",
        "armed_fraction": None,
        "publish_threshold": 0.8,
        "shape": "dated",
        "vault_rule": "not_applicable:dated",
        "text": "An old claim.",
        "review_date": "2030-12-31",
    }
    record = SealedRecord.model_validate(legacy)
    assert record.label is None
    assert record.formed_on == []
    assert record.triggers == []


# --------------------------------------------------------------------------- #
# Chain integrity                                                              #
# --------------------------------------------------------------------------- #


def test_chain_verifies_with_the_new_fields(registry: Path) -> None:
    seal(make_emergence(), registry_path=registry)
    seal(make_termination(), registry_path=registry)
    seal(
        make_emergence(
            entry_id="future:near:second", label="Second", text="A third claim. " * 12
        ),
        registry_path=registry,
    )
    report = verify_chain(registry)
    assert report.ok and report.count == 3


def test_editing_a_sealed_slate_field_breaks_the_chain(registry: Path) -> None:
    seal(make_emergence(), registry_path=registry)
    seal(make_termination(), registry_path=registry)
    lines = registry.read_text(encoding="utf-8").splitlines()
    first = json.loads(lines[0])
    first["label"] = "Quietly Improved Later"
    lines[0] = json.dumps(first, sort_keys=True, separators=(",", ":"))
    registry.write_text("\n".join(lines) + "\n", encoding="utf-8")
    report = verify_chain(registry)
    assert not report.ok
    assert "altered after sealing" in (report.reason or "")


def test_assert_prefix_intact_catches_a_rewritten_prefix(registry: Path) -> None:
    seal(make_emergence(), registry_path=registry)
    baseline = fut.chain_prefix(registry, 10**6)
    seal(make_termination(), registry_path=registry)
    fut.assert_prefix_intact(registry, baseline)  # appending is fine

    registry.write_text(
        "\n".join(registry.read_text(encoding="utf-8").splitlines()[1:]) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(RuntimeError, match="append-only"):
        fut.assert_prefix_intact(registry, baseline)


def test_second_order_chains_are_readable_off_the_ledger(registry: Path) -> None:
    parent = seal(make_emergence(), registry_path=registry)
    seal(
        make_emergence(
            entry_id="future:mid:child",
            label="Child Machine",
            text="A machine standing on a machine that does not exist yet. " * 4,
            band="mid",
            opens_by=2120,
            closes_by=2160,
            formed_on=[CARD_A, fut.candidate_ref(parent.entry_id)],
        ),
        registry_path=registry,
    )
    chains = fut.formation_chains(fut.load_slate(registry))
    assert chains == {"future:mid:child": [parent.entry_id]}
    assert fut.slate_summary(fut.load_slate(registry))["second_order"] == 1


# --------------------------------------------------------------------------- #
# The quality gate                                                             #
# --------------------------------------------------------------------------- #


def gate(entry, **kwargs):
    kwargs.setdefault("band", "near")
    kwargs.setdefault("known_card_ids", {CARD_A, CARD_B, CARD_C})
    return fut.quality_gate(entry, **kwargs)


def test_a_complete_emergence_passes() -> None:
    assert gate(make_emergence()).ok


def test_a_complete_termination_passes() -> None:
    assert gate(make_termination(), band="termination").ok


@pytest.mark.parametrize(
    ("overrides", "expected"),
    [
        ({"text": ""}, "empty pronouncement"),
        (
            {"text": "The head produced no final answer within 4 turns."},
            "ran out of turns",
        ),
        ({"text": "Too short."}, "stub"),
        ({"cited_card_ids": []}, "stands on nothing"),
        ({"cited_card_ids": ["machine:not-in-this-corpus"]}, "stands on nothing"),
        ({"opens_by": 2150}, "outside the near band"),
        ({"closes_by": 2035}, "does not follow opens_by"),
        ({"closes_by": 2500}, "runs past the near band"),
        ({"discriminator": None}, "no counterfactual discriminator"),
        ({"discriminator": "yes"}, "too short"),
        ({"claim": None}, "no one-sentence claim"),
        ({"label": ""}, "no label"),
        ({"domain": "vibes"}, "is not one of"),
        ({"formed_on": []}, "formed_on is empty"),
        ({"formed_on": ["machine:ghost"]}, "references nothing"),
    ],
)
def test_gate_rejections(overrides: dict, expected: str) -> None:
    result = gate(make_emergence(**overrides))
    assert not result.ok
    assert any(expected in failure for failure in result.failures), result.failures


def test_gate_rejects_a_duplicate_label_across_punctuation() -> None:
    result = gate(make_emergence(), seen_labels=["  fixture   COMMONS!! "])
    assert not result.ok
    assert any("duplicate label" in f for f in result.failures)


@pytest.mark.parametrize(
    ("overrides", "expected"),
    [
        ({"mode": "evaporation"}, "is not one of"),
        ({"target_card_id": "machine:ghost"}, "not a card in this corpus"),
    ],
)
def test_termination_gate_rejections(overrides: dict, expected: str) -> None:
    result = gate(make_termination(**overrides), band="termination")
    assert not result.ok
    assert any(expected in failure for failure in result.failures), result.failures


def test_gate_accepts_a_candidate_reference_only_once_it_is_sealed() -> None:
    entry = make_emergence(formed_on=[fut.candidate_ref("future:near:earlier")])
    assert not gate(entry).ok
    assert gate(entry, known_entry_ids={"future:near:earlier"}).ok


def test_gate_reports_every_failure_not_only_the_first() -> None:
    result = gate(make_emergence(text="", discriminator=None, domain="vibes"))
    assert len(result.failures) >= 3


# --------------------------------------------------------------------------- #
# Field shaping                                                                #
# --------------------------------------------------------------------------- #


def test_window_keeps_the_leverage_keys_the_review_pass_reads() -> None:
    window = fut.build_window(
        2040,
        2060,
        leverage={"counterfactual_discriminator": "An observable.", "opening_signal": " x "},
    )
    assert window["opens_by"] == 2040 and window["closes_by"] == 2060
    assert window["counterfactual_discriminator"] == "An observable."
    assert window["opening_signal"] == "x"
    assert window["closing_condition"] is None


def test_review_date_falls_back_when_a_window_never_closes() -> None:
    band = fut.band_for("far")
    assert fut.review_date_for({"opens_by": 2300, "closes_by": None}, band=band) == "2320-12-31"
    assert fut.review_date_for({"opens_by": 2520, "closes_by": None}, band=band) == "2526-12-31"


def test_compact_triggers_projects_the_verified_set() -> None:
    triggers = fut.compact_triggers(
        [
            {"signal": "a", "threshold": "3", "currently_armed": True, "vouched_by": "tension:x"},
            {"signal": "", "threshold": "ignored"},
            "not a mapping",
        ]
    )
    assert triggers == [
        {"signal": "a", "threshold": "3", "armed": True, "vouched_by": "tension:x"}
    ]


def test_band_lookup_covers_terminations() -> None:
    assert fut.band_for("termination") is fut.TERMINATION_BAND
    with pytest.raises(ValueError, match="unknown band"):
        fut.band_for("someday")


# --------------------------------------------------------------------------- #
# Reading the model's output back                                              #
# --------------------------------------------------------------------------- #


class FakeResult:
    """A ``HeadResult``-shaped stand-in for one live prophecy run."""

    def __init__(self, *, text: str, composer: dict, cited: list[str] | None = None) -> None:
        self.head = "prophecy"
        self.text = text
        self.cited_card_ids = list(cited or [])
        self.trace_id = "fake-trace"
        self.trace_path = None
        self.provider = "fake"
        self.model = "fake-model"
        self.corpus_manifest_hash = "deadbeef"
        self.context_assembler = "prophecy:causal_chain"
        self.stop_reason = "final"
        self.sidecar = {
            "pronouncement": text,
            "register": "seldon",
            "composer_sidecar": composer,
            "trigger_conditions": [
                {"signal": "a signal", "threshold": "3", "currently_armed": False}
            ],
            "armed_fraction": 0.0,
            "window": {"counterfactual_discriminator": "A brief-supplied observable."},
            "atlas_view": "/atlas/?y=2026&nodes=machine:x",
        }


def composer_payload(**overrides) -> dict:
    payload = {
        "label": "Model Named Machine",
        "domain": "ecology",
        "opens_by": 2044,
        "closes_by": 2061,
        "formed_on": [CARD_B],
        "claim": "A one-sentence falsifiable claim about 2061.",
        "discriminator": "The observable that separates it from business as usual.",
        "probability": 0.55,
    }
    payload.update(overrides)
    return payload


def test_build_entry_reads_the_model_fields_and_unions_the_parents(
    corpus: gfs.Corpus,
) -> None:
    spec = gfs.Spec(
        key="fixture", band="near", brief_id="brief:x", angle="a", parents=(CARD_A,)
    )
    result = FakeResult(
        text="A pronouncement long enough to clear the floor. " * 5,
        composer=composer_payload(),
        cited=[CARD_A],
    )
    entry, report = gfs.build_entry(spec, result, corpus, {})
    assert entry.label == "Model Named Machine"
    assert entry.domain == "ecology"
    assert entry.window["opens_by"] == 2044 and entry.window["closes_by"] == 2061
    assert entry.formed_on == [CARD_A, CARD_B]  # spec parents first, model's after
    assert entry.probability == 0.55
    assert report["grounding"] == "cite_markers"
    assert gate(entry).ok


def test_build_entry_swaps_a_reversed_window(corpus: gfs.Corpus) -> None:
    spec = gfs.Spec(key="f", band="near", brief_id="b", angle="a", parents=(CARD_A,))
    result = FakeResult(
        text="P" * 200, composer=composer_payload(opens_by=2061, closes_by=2044)
    )
    entry, _ = gfs.build_entry(spec, result, corpus, {})
    assert entry.window["opens_by"] == 2044 and entry.window["closes_by"] == 2061


def test_build_entry_drops_a_model_parent_the_corpus_does_not_know(
    corpus: gfs.Corpus,
) -> None:
    spec = gfs.Spec(key="f", band="near", brief_id="b", angle="a", parents=(CARD_A,))
    result = FakeResult(
        text="P" * 200, composer=composer_payload(formed_on=["machine:invented-by-the-model"])
    )
    entry, _ = gfs.build_entry(spec, result, corpus, {})
    assert entry.formed_on == [CARD_A]


def test_bare_ids_in_the_prose_ground_a_run_that_dropped_the_markers(
    corpus: gfs.Corpus,
) -> None:
    spec = gfs.Spec(key="f", band="near", brief_id="b", angle="a", parents=(CARD_A,))
    result = FakeResult(
        text=f"It descends from {CARD_A}, which the corpus records. " + "P" * 160,
        composer=composer_payload(),
    )
    entry, report = gfs.build_entry(spec, result, corpus, {})
    assert report["grounding"] == "bare_ids"
    assert entry.cited_card_ids == [CARD_A]


def test_an_id_only_in_the_sidecar_does_not_ground_the_run(corpus: gfs.Corpus) -> None:
    spec = gfs.Spec(key="f", band="near", brief_id="b", angle="a", parents=(CARD_A,))
    result = FakeResult(text="P" * 200, composer=composer_payload(formed_on=[CARD_A]))
    entry, report = gfs.build_entry(spec, result, corpus, {})
    assert report["grounding"] == "none"
    assert not gate(entry).ok


def test_atlas_view_points_at_the_records_own_machines_and_year(
    corpus: gfs.Corpus,
) -> None:
    spec = gfs.Spec(key="f", band="near", brief_id="b", angle="a", parents=(CARD_A,))
    result = FakeResult(text="P" * 200, composer=composer_payload(), cited=[CARD_A])
    entry, _ = gfs.build_entry(spec, result, corpus, {})
    assert "y=2044" in entry.atlas_view
    assert CARD_A in entry.atlas_view
    assert "machine:x" not in entry.atlas_view  # not the run's bound-node walk


def test_year_and_probability_coercion() -> None:
    assert gfs._as_year("around 2140 or so") == 2140
    assert gfs._as_year(2044) == 2044
    assert gfs._as_year("soon") is None
    assert gfs._as_probability("0.4") == 0.4
    assert gfs._as_probability(65) == 0.65
    assert gfs._as_probability("very likely") is None


# --------------------------------------------------------------------------- #
# The batch: budget, cache, idempotence                                        #
# --------------------------------------------------------------------------- #


@pytest.fixture
def fake_slate(monkeypatch: pytest.MonkeyPatch) -> tuple[gfs.Spec, ...]:
    specs = (
        gfs.Spec(
            key="alpha",
            band="near",
            brief_id="brief:fixture",
            angle="An angle.",
            parents=(CARD_A,),
            domain="tech",
        ),
        gfs.Spec(
            key="beta",
            band="mid",
            brief_id="brief:fixture",
            angle="Another angle.",
            parents=(CARD_B,),
            forms_on=("alpha",),
            domain="politics",
        ),
    )
    monkeypatch.setattr(
        gfs,
        "specs_for_band",
        lambda band, **_: tuple(s for s in specs if band in (s.band, "all")),
    )
    return specs


class CountingAsk:
    """A fake ``ask`` that records how often it was actually called."""

    def __init__(self) -> None:
        self.calls = 0

    def __call__(self, question: str, **kwargs) -> FakeResult:
        self.calls += 1
        # Answer inside whatever band the question's header declares, the way a
        # cooperative model would: "A NEW MACHINE, 2080–2200."
        start, end = (int(y) for y in question.split("\n", 1)[0].rstrip(".").split(", ")[-1].split("–"))
        opens = start + 10
        return FakeResult(
            text=f"A grounded pronouncement about {CARD_A}. " + "P" * 180,
            composer=composer_payload(
                label=f"Machine {self.calls}",
                opens_by=opens,
                closes_by=opens + 15,
                formed_on=[CARD_A],
            ),
            cited=[CARD_A],
        )


def run_batch(band: str, *, ask, registry: Path, cache: Path, db: Path, **kwargs):
    return gfs.generate(
        band=band,
        registry_path=registry,
        cache_dir=cache,
        db_path=db,
        ask_fn=ask,
        **kwargs,
    )


def test_batch_seals_and_is_idempotent(
    fake_slate, registry: Path, tmp_path: Path, corpus_db: Path
) -> None:
    cache = tmp_path / "cache"
    ask = CountingAsk()
    first = run_batch("all", ask=ask, registry=registry, cache=cache, db=corpus_db)
    assert len(first["sealed"]) == 2
    assert ask.calls == 2
    assert first["chain_ok"]

    second = run_batch("all", ask=ask, registry=registry, cache=cache, db=corpus_db)
    assert second["sealed"] == []
    assert len(second["skipped"]) == 2
    assert ask.calls == 2, "an already-sealed entry must not be re-asked"


def test_the_cache_replays_a_completed_run_after_the_registry_is_lost(
    fake_slate, registry: Path, tmp_path: Path, corpus_db: Path
) -> None:
    cache = tmp_path / "cache"
    ask = CountingAsk()
    run_batch("near", ask=ask, registry=registry, cache=cache, db=corpus_db)
    assert ask.calls == 1

    registry.unlink()
    replay = run_batch("near", ask=ask, registry=registry, cache=cache, db=corpus_db)
    assert ask.calls == 1, "the cache, not the model, must answer the second time"
    assert replay["cache_hits"] == 1
    assert len(replay["sealed"]) == 1


def test_the_batch_chains_the_second_order_band(
    fake_slate, registry: Path, tmp_path: Path, corpus_db: Path
) -> None:
    ask = CountingAsk()
    run_batch("all", ask=ask, registry=registry, cache=tmp_path / "c", db=corpus_db)
    chains = fut.formation_chains(fut.load_slate(registry))
    assert chains == {"future:mid:beta": ["future:near:alpha"]}


def test_the_budget_caps_live_calls(
    fake_slate, registry: Path, tmp_path: Path, corpus_db: Path
) -> None:
    ask = CountingAsk()
    outcome = run_batch(
        "all", ask=ask, registry=registry, cache=tmp_path / "c", db=corpus_db, max_calls=1
    )
    assert ask.calls == 1
    assert len(outcome["sealed"]) == 1
    assert any("budget" in d["why"] for d in outcome["dropped"])


def test_a_garbage_run_is_retried_once_then_dropped(
    fake_slate, registry: Path, tmp_path: Path, corpus_db: Path
) -> None:
    calls = {"n": 0}

    def garbage(question: str, **kwargs) -> FakeResult:
        calls["n"] += 1
        return FakeResult(text="too short", composer={})

    outcome = run_batch(
        "near", ask=garbage, registry=registry, cache=tmp_path / "c", db=corpus_db
    )
    assert calls["n"] == 2, "one retry, then give up"
    assert outcome["sealed"] == []
    assert "garbage output" in outcome["dropped"][0]["why"]


def test_dry_run_writes_nothing(
    fake_slate, registry: Path, tmp_path: Path, corpus_db: Path
) -> None:
    run_batch(
        "all",
        ask=CountingAsk(),
        registry=registry,
        cache=tmp_path / "c",
        db=corpus_db,
        dry_run=True,
    )
    assert not registry.exists()


def test_a_spec_naming_an_unknown_parent_is_dropped_before_it_costs_a_call(
    registry: Path, tmp_path: Path, corpus_db: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        gfs,
        "specs_for_band",
        lambda band, **_: (
            gfs.Spec(
                key="typo",
                band="near",
                brief_id="brief:fixture",
                angle="a",
                parents=("machine:this-id-does-not-exist",),
            ),
        ),
    )
    ask = CountingAsk()
    outcome = run_batch("near", ask=ask, registry=registry, cache=tmp_path / "c", db=corpus_db)
    assert ask.calls == 0
    assert "bad parents" in outcome["dropped"][0]["why"]


# --------------------------------------------------------------------------- #
# The real slate declaration                                                   #
# --------------------------------------------------------------------------- #


def test_every_spec_has_a_unique_entry_id() -> None:
    ids = [s.entry_id for s in gfs.all_specs()]
    assert len(ids) == len(set(ids))


def test_every_second_order_reference_points_at_an_earlier_band() -> None:
    order = {band: index for index, band in enumerate(gfs.BAND_ORDER)}
    by_key = {s.key: s for s in gfs.all_specs()}
    for spec in gfs.all_specs():
        for parent_key in spec.forms_on:
            assert parent_key in by_key, f"{spec.key} forms on unknown {parent_key}"
            assert order[by_key[parent_key].band] < order[spec.band], (
                f"{spec.key} ({spec.band}) forms on {parent_key} "
                f"({by_key[parent_key].band}) — the substrate must be sealed first"
            )


def test_every_spec_declares_a_domain_in_the_enum() -> None:
    for spec in gfs.SLATE:
        assert spec.domain in fut.DOMAINS


def test_terminations_target_the_machine_they_name() -> None:
    for spec in gfs.termination_specs():
        assert spec.target and spec.target in spec.parents


# --------------------------------------------------------------------------- #
# The necrology band                                                           #
# --------------------------------------------------------------------------- #
#
# The user's ask was "every ongoing machine should have a predicted end, with an
# expected time range". What makes that true rather than aspirational: the
# target set comes from the DB (not a hand list that silently goes stale), a
# machine already carrying a sealed ending is not asked twice, and the mode
# framing does not push the answer toward the shape it is easiest to write.


def test_the_necrology_targets_every_living_card(corpus: gfs.Corpus) -> None:
    specs = gfs.necrology_specs(corpus)
    assert {s.target for s in specs} == {CARD_A, CARD_B, CARD_C}
    assert all(s.band == "termination" for s in specs)
    assert all(s.target in s.parents for s in specs)


def test_the_necrology_skips_targets_that_already_have_a_sealed_ending(
    corpus: gfs.Corpus,
) -> None:
    specs = gfs.necrology_specs(corpus, sealed_targets={CARD_A})
    assert {s.target for s in specs} == {CARD_B, CARD_C}


def test_the_necrology_skips_cards_the_corpus_calls_dead(
    corpus_db: Path, tmp_path: Path
) -> None:
    dead = tmp_path / "dead.duckdb"
    dead.write_bytes(corpus_db.read_bytes())
    conn = duckdb.connect(str(dead))
    conn.execute("UPDATE cards SET is_currently_active = FALSE WHERE id = ?", [CARD_B])
    conn.close()
    assert CARD_B not in {s.target for s in gfs.necrology_specs(gfs.load_corpus(dead))}


def test_every_necrology_spec_names_a_brief_that_exists(corpus: gfs.Corpus) -> None:
    known = {b["id"] for b in corpus.briefs}
    for spec in gfs.necrology_specs(corpus):
        assert spec.brief_id in known, f"{spec.key} invented a brief id"


def test_the_necrology_ranks_the_most_strained_machine_first(
    corpus: gfs.Corpus,
) -> None:
    """CARD_A carries the fixture's only loading tension, so it leads."""
    assert gfs.necrology_specs(corpus)[0].target == CARD_A


def test_the_mode_menu_lists_all_four_modes_exactly_once() -> None:
    menu = gfs._mode_menu(CARD_A)
    assert len(menu) == len(fut.TERMINATION_MODES)
    joined = " ".join(menu)
    for mode in fut.TERMINATION_MODES:
        assert joined.count(mode) == 1


def test_the_mode_menu_rotation_is_stable_but_not_constant() -> None:
    """Same target, same order — otherwise the cache key moves under a re-run.
    Different targets, different first mode — otherwise list position becomes a
    hidden prior applied uniformly across the whole corpus."""
    assert gfs._mode_menu(CARD_A) == gfs._mode_menu(CARD_A)
    firsts = {gfs._mode_menu(f"machine:fixture-{i}")[0] for i in range(40)}
    assert len(firsts) == len(fut.TERMINATION_MODES)


def test_the_termination_question_does_not_presuppose_a_successor(
    corpus: gfs.Corpus,
) -> None:
    """The first slate's 12/19 succession skew traced to wording that assumed
    an heir before the model had chosen a mode."""
    question = gfs.termination_question(gfs.necrology_specs(corpus)[0], corpus)
    assert "what takes over the function" not in question
    assert "ambient" in question and '"none"' in question


def test_the_mode_instruction_warns_off_all_four_modes_equally(
    corpus: gfs.Corpus,
) -> None:
    """The second bias, and the subtler one.

    The first de-biasing attempt said "do not reach for succession … equally,
    do not reach for rupture" and described the other two approvingly in the
    same breath. That is not neutrality, it is a different thumb on the scale,
    and the first 19 records proved it: 15 zombie, 4 sublimation, 0 succession,
    0 rupture. Every mode must now carry its own named reflex, so the warning
    is uniform and no mode is quietly recommended.
    """
    import re

    question = gfs.termination_question(gfs.necrology_specs(corpus)[0], corpus)
    named = set(re.findall(r"(\w+) (?:is )?the reflex", question))
    assert named == set(fut.TERMINATION_MODES), (
        "each mode needs its own named reflex — warning off a subset endorses "
        f"the remainder; got {sorted(named)}"
    )


def test_the_termination_question_demands_both_window_bounds(
    corpus: gfs.Corpus,
) -> None:
    question = gfs.termination_question(gfs.necrology_specs(corpus)[0], corpus)
    assert "opens_by" in question and "closes_by" in question
    assert "Both bounds are required" in question


def test_a_termination_without_a_closing_bound_is_gated_out() -> None:
    """The range is the deliverable. An open-ended death window answers
    "when does it end" with "eventually", which no outcome can miss."""
    entry = make_termination(closes_by=None)
    gate = fut.quality_gate(entry, band="termination")
    assert not gate.ok
    assert any("closes_by" in f for f in gate.failures)


def test_an_emergence_may_still_be_open_ended() -> None:
    """The new rule is termination-specific and must not leak sideways."""
    gate = fut.quality_gate(make_emergence(closes_by=None), band="near")
    assert gate.ok, gate.failures


def test_the_termination_band_reaches_nearer_than_the_emergence_bands() -> None:
    """Empirically driven, not aesthetic.

    Over the full living corpus, 14 of 23 dropped necrology records were
    dropped solely because the head answered ``opens_by`` 2027–2029 against a
    2030 floor — and they were the fastest-moving machines in the corpus, for
    which "this ends inside five years" is the honest reading. A new machine
    needs room to form before it can be claimed; an old one under load does not.
    """
    assert fut.TERMINATION_BAND.year_start == 2027
    assert fut.TERMINATION_BAND.year_start < fut.band_for("near").year_start
    near_term = make_termination(opens_by=2028, closes_by=2034)
    assert fut.quality_gate(near_term, band="termination").ok
