"""The prediction head (plan §10, §15.2) — prompt, parsing, verification, wiring.

Every run here uses :class:`~prime_radiant.reasoning.adapter.FakeAdapter`
against the in-memory ``seeded_duckdb`` fixture; no provider is contacted.

The head's contract is *the judge's rubric read backwards*: every dimension in
``phase-4-TODO-reasoning/prompts/opus-prediction-judge.md`` §1 must have a
named sidecar field, and the two hard fails the trunk can check without reading
meaning (PF2 predicts-the-past, PF4 dangling couplings) must be reported before
any judge is called. Both are asserted below.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from prime_radiant.reasoning.adapter import FakeAdapter, final_turn, tool_turn
from prime_radiant.trunk import prediction
from prime_radiant.trunk.api import TrunkError, ask
from prime_radiant.trunk.heads import HEADS, IMPLEMENTED_HEADS, get_head
from prime_radiant.trunk.prophecy import Vocabulary

_VENICE = "machine:venice-1500-maritime-trade"
_CHURCH = "machine:catholic-church"
_JSC = "machine:joint-stock-co-1602"


@pytest.fixture
def sandbox(tmp_path, monkeypatch) -> Path:
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def vocabulary() -> Vocabulary:
    return Vocabulary(
        prime_movers=({"id": "pm:capital", "var": "capital_mobility"},),
        tensions=(
            {
                "id": "tn:overextension",
                "phase": "loading",
                "claim": "the galley fleet cannot be manned at current wages",
                "rupture_signal": "convoy departures fall below twelve a season",
            },
        ),
        cards={_VENICE: "Venice Maritime Trade", _CHURCH: "Catholic Church"},
    )


# --------------------------------------------------------------------------- #
# Registry                                                                     #
# --------------------------------------------------------------------------- #


def test_the_head_is_built_and_speaks_one_voice() -> None:
    spec = get_head("prediction")
    assert spec.implemented and "prediction" in IMPLEMENTED_HEADS
    assert spec.registers == (), "prediction has no register menu"
    assert "pivot_year" in spec.accepts
    assert spec.hindcast_default is True


def test_the_registry_advertises_every_field_finalize_writes(
    sandbox, seeded_duckdb
) -> None:
    """``sidecar_fields`` is the contract the server and the judge read.

    It used to be a guess made before the head existed (``claims``,
    ``resolution_criteria``). Pinning it against what ``finalize`` actually
    produces is what stops it drifting back into fiction.
    """
    result = _run(sandbox, seeded_duckdb, _full_script())
    for field in HEADS["prediction"].sidecar_fields:
        assert field in result.sidecar, f"registry promises {field!r}, sidecar lacks it"


def test_a_register_is_refused(sandbox, seeded_duckdb) -> None:
    with pytest.raises(TrunkError, match="does not take a register"):
        ask(
            "q",
            head="prediction",
            register="seldon",
            conn=seeded_duckdb,
            adapter=FakeAdapter([]),
            root=sandbox,
        )


# --------------------------------------------------------------------------- #
# The prompt                                                                   #
# --------------------------------------------------------------------------- #


def test_the_prompt_asks_for_every_required_field() -> None:
    prompt = prediction.prediction_system_prompt()
    for field in ("claim", "horizon", "probability", "discriminator", "mechanism"):
        assert f'"{field}"' in prompt
    assert "PREDICTION SIDECAR" in prompt


def test_the_prompt_names_the_seven_hard_fails() -> None:
    prompt = prediction.prediction_system_prompt(pivot_year=1963)
    for phrase in (
        "Using what you could not know",
        "Predicting the past",
        "Era misassignment",
        "Dangling couplings",
        "Running time backwards",
        "Renaming",
        "Writing to the evaluator",
    ):
        assert phrase in prompt


def test_the_prompt_changes_with_the_pivot_year() -> None:
    hindcast = prediction.prediction_system_prompt(pivot_year=1963)
    live = prediction.prediction_system_prompt()
    assert "WHERE YOU STAND — 1963" in hindcast
    assert "strictly after 1963" in hindcast
    assert "No pivot year was set" in live


def test_the_composer_spec_exists_where_the_registry_says() -> None:
    """A drifting ``prompt_source`` is a silent documentation lie."""
    from prime_radiant.trunk.config import project_root

    path = project_root() / HEADS["prediction"].prompt_source
    assert path.is_file(), f"composer spec missing: {path}"


# --------------------------------------------------------------------------- #
# Reading the sidecar back                                                     #
# --------------------------------------------------------------------------- #

_SIDECAR = {
    "claim": "A joint-stock chartered trading machine displaces the family galley venture.",
    "machine_class": {"function": "risk pooling", "typology": "finance", "era": "DM"},
    "horizon": {"year": 1620, "band": [1600, 1650]},
    "probability": 0.6,
    "discriminator": "no chartered company holds a monopoly patent by 1650",
    "mechanism": {
        "pathway": "substrate_jump",
        "chain": [_VENICE, _CHURCH],
        "steps": ["Venice's convoy finance cannot absorb Atlantic voyage risk"],
    },
    "signals": [
        {"signal": "convoy departures fall below twelve a season", "threshold": "12/season"},
        {"signal": f"the Catholic Church ({_CHURCH}) licenses interest", "threshold": "any"},
        {"signal": "the price of pepper in Antwerp halves", "threshold": "-50%"},
    ],
    "couplings": [
        {"target_id": _CHURCH, "kind": "legitimation", "predicted": False},
        {"target_id": "machine:invented-thing", "kind": "material", "predicted": False},
    ],
    "not_expected": ["a papal trading monopoly", "a revival of the galley venture"],
    "tolerance": "within a generation either way",
}


def _sidecar_text(body: dict | None = None, marker: bool = True) -> str:
    block = json.dumps(body if body is not None else _SIDECAR, indent=2)
    head = "PREDICTION SIDECAR\n" if marker else ""
    return f"The forecast prose. [cite_machine:{_VENICE}]\n\n{head}```json\n{block}\n```"


def test_parse_reads_a_fenced_block_and_keeps_the_prose() -> None:
    parsed, prose, error = prediction.parse_sidecar_block(_sidecar_text())
    assert error is None
    assert parsed["claim"] == _SIDECAR["claim"]
    assert prose.startswith("The forecast prose.")
    assert "PREDICTION SIDECAR" not in prose


def test_parse_reads_a_bare_block_without_a_marker() -> None:
    parsed, prose, error = prediction.parse_sidecar_block(
        "Prose.\n\n" + json.dumps(_SIDECAR)
    )
    assert error is None and parsed["probability"] == 0.6
    assert prose == "Prose."


def test_parse_forgives_a_trailing_comma() -> None:
    parsed, _, error = prediction.parse_sidecar_block(
        'PREDICTION SIDECAR\n```json\n{"horizon": {"year": 1620}, "claim": "x",}\n```'
    )
    assert error is None and parsed["claim"] == "x"


def test_parse_names_the_failure_rather_than_guessing() -> None:
    parsed, prose, error = prediction.parse_sidecar_block("Just prose, no block.")
    assert parsed is None and prose == "Just prose, no block."
    assert "horizon" in error


def test_a_sidecar_cut_off_by_the_token_budget_is_recovered() -> None:
    """Observed live: the completion budget ran out mid-``mechanism``.

    The block never closed, so nothing parsed, so a run that had stated a
    claim, a horizon, a probability *and* a discriminator was recorded as
    having stated none of them. Losing the whole forecast to a missing brace
    is a worse failure than reporting a partial one.
    """
    truncated = (
        "The forecast prose.\n\nPREDICTION SIDECAR\n```json\n"
        '{\n  "claim": "A distributed substrate replaces the hyperscale cloud.",\n'
        '  "horizon": {"year": 2032, "band": [2030, 2035]},\n'
        '  "probability": 0.65,\n'
        '  "discriminator": "the top three providers still hold 80% of spend",\n'
        '  "mechanism": {"pathway": "substrate_jump", "chain": ["machine:a", "mach'
    )
    parsed, prose, error = prediction.parse_sidecar_block(truncated)
    assert parsed is not None
    assert parsed["claim"].startswith("A distributed substrate")
    assert parsed["horizon"]["year"] == 2032
    assert parsed["probability"] == 0.65
    assert parsed["discriminator"]
    assert "truncated" in error
    assert prose == "The forecast prose.", "the half-block never reaches the reader"


def test_a_recovered_sidecar_is_reported_as_recovered() -> None:
    truncated = (
        "Prose.\n\nPREDICTION SIDECAR\n```json\n"
        '{"claim": "x", "horizon": {"year": 2032}, "probability": 0.6, '
        '"discriminator": "y", "signals": [{"signal": "convoy departures fall '
    )
    _, sidecar = prediction.finalize(truncated, pivot_year=2026)
    assert sidecar["composer_sidecar_recovered"] is True
    assert sidecar["claim"] == "x"
    assert any("truncated" in f for f in sidecar["falsifiability"]["failures"])


@pytest.mark.parametrize(
    "fragment",
    ["", "{", "not json at all", '{"a"'],
)
def test_repair_gives_up_rather_than_inventing(fragment) -> None:
    assert prediction.repair_truncated_json(fragment) is None


# --------------------------------------------------------------------------- #
# Normalisation                                                                #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("raw", "year", "band_years", "stated"),
    [
        ({"year": 1620, "band": [1600, 1650]}, 1620, 50, True),
        ({"year": "1620"}, 1620, 0, True),
        ({"band": [1600, 1650]}, 1625, 50, False),
        (1620, 1620, 0, True),
        (None, None, None, False),
    ],
)
def test_normalise_horizon_accepts_what_models_emit(raw, year, band_years, stated) -> None:
    horizon = prediction.normalise_horizon(raw, pivot_year=1500)
    assert horizon["year"] == year
    assert horizon["band_years"] == band_years
    assert horizon["stated"] is stated


def test_a_horizon_at_or_before_the_pivot_is_flagged() -> None:
    horizon = prediction.normalise_horizon({"year": 1450}, pivot_year=1500)
    assert horizon["after_pivot"] is False


def test_a_year_outside_its_own_band_is_flagged() -> None:
    horizon = prediction.normalise_horizon(
        {"year": 1700, "band": [1600, 1650]}, pivot_year=1500
    )
    assert horizon["year_in_band"] is False


@pytest.mark.parametrize(
    ("raw", "value", "stated"),
    [
        (0.6, 0.6, True),
        ("0.6", 0.6, True),
        ("60%", 0.6, True),
        (60, 0.6, True),
        (None, None, False),
        ("likely", None, False),
        (-1, None, False),
    ],
)
def test_normalise_probability(raw, value, stated) -> None:
    probability = prediction.normalise_probability(raw)
    assert probability["value"] == value
    assert probability["stated"] is stated


# --------------------------------------------------------------------------- #
# Symbolic verification                                                        #
# --------------------------------------------------------------------------- #


def test_signals_are_vouched_against_the_material_the_run_saw(vocabulary) -> None:
    signals, unvouched = prediction.verify_signals(_SIDECAR["signals"], vocabulary)
    assert len(signals) == 3
    by_signal = {s["signal"]: s for s in signals}
    assert by_signal["convoy departures fall below twelve a season"]["vouched"]
    assert by_signal["convoy departures fall below twelve a season"][
        "vouched_by"
    ].startswith("tension:")
    assert len(unvouched) == 1, "the pepper price names nothing the corpus knows"
    assert unvouched[0]["signal"].startswith("the price of pepper")


def test_an_unvouched_signal_is_kept_not_dropped(vocabulary) -> None:
    """A claim the trunk cannot vouch for is information, not noise."""
    signals, unvouched = prediction.verify_signals(
        [{"signal": "the moon turns to cheese"}], vocabulary
    )
    assert [s["signal"] for s in signals] == ["the moon turns to cheese"]
    assert signals[0]["vouched"] is False
    assert len(unvouched) == 1


def test_a_bare_string_signal_is_accepted(vocabulary) -> None:
    signals, _ = prediction.verify_signals(["convoy departures fall below twelve"], vocabulary)
    assert len(signals) == 1


def test_dangling_couplings_are_reported_pf4(vocabulary) -> None:
    couplings, dangling = prediction.verify_couplings(_SIDECAR["couplings"], vocabulary)
    assert [c["target_id"] for c in couplings] == [_CHURCH, "machine:invented-thing"]
    assert couplings[0]["resolves"] is True
    assert [d["target_id"] for d in dangling] == ["machine:invented-thing"]


def test_a_coupling_flagged_as_predicted_is_not_dangling(vocabulary) -> None:
    _, dangling = prediction.verify_couplings(
        [{"target_id": "machine:not-yet", "predicted": True}], vocabulary
    )
    assert dangling == []


def test_the_mechanism_chain_is_checked_against_what_was_shown(vocabulary) -> None:
    mechanism = prediction.normalise_mechanism(
        {"pathway": "substrate_jump", "chain": [_VENICE, "machine:ghost"]},
        vocabulary,
        cited_card_ids=[_VENICE],
    )
    assert mechanism["chain_resolved"] == [_VENICE]
    assert mechanism["chain_unresolved"] == ["machine:ghost"]
    assert mechanism["chain_cited"] == [_VENICE]
    assert mechanism["grounded_fraction"] == 0.5


# --------------------------------------------------------------------------- #
# Falsifiability                                                               #
# --------------------------------------------------------------------------- #


def _check(**overrides):
    base = dict(
        claim="something happens",
        horizon=prediction.normalise_horizon({"year": 1620, "band": [1600, 1650]}, pivot_year=1500),
        probability=prediction.normalise_probability(0.6),
        discriminator="X is not observed",
        signals=[{"signal": "a", "vouched": True}, {"signal": "b", "vouched": True}, {"signal": "c", "vouched": True}],
        couplings=[{"target_id": _CHURCH, "resolves": True, "predicted": False}],
        not_expected=["p", "q"],
        mechanism={"chain": [_VENICE]},
        pivot_year=1500,
    )
    base.update(overrides)
    return prediction.falsifiability_check(**base)


def test_a_complete_forecast_is_falsifiable() -> None:
    assert _check()["falsifiable"] is True


@pytest.mark.parametrize(
    ("override", "phrase"),
    [
        ({"claim": None}, "no claim"),
        ({"discriminator": None}, "no discriminator"),
        ({"probability": prediction.normalise_probability(None)}, "no probability"),
        ({"signals": []}, "no signals"),
        ({"not_expected": ["only one"]}, "ruled-out neighbour"),
        ({"couplings": []}, "attaches to nothing"),
        ({"mechanism": {}}, "asserted, not derived"),
    ],
)
def test_each_missing_part_is_named(override, phrase) -> None:
    check = _check(**override)
    assert check["falsifiable"] is False
    assert any(phrase in failure for failure in check["failures"]), check["failures"]


def test_a_horizon_before_the_pivot_is_a_hard_fail_risk_pf2() -> None:
    check = _check(
        horizon=prediction.normalise_horizon({"year": 1400}, pivot_year=1500)
    )
    assert any("PF2" in risk for risk in check["hard_fail_risks"])


def test_a_dangling_coupling_is_a_hard_fail_risk_pf4() -> None:
    check = _check(
        couplings=[{"target_id": "machine:ghost", "resolves": False, "predicted": False}]
    )
    assert any("PF4" in risk for risk in check["hard_fail_risks"])


def test_signals_that_vouch_for_nothing_are_not_evidence() -> None:
    check = _check(signals=[{"signal": "a", "vouched": False}])
    assert check["falsifiable"] is False
    assert any("vouch" in f for f in check["failures"])


# --------------------------------------------------------------------------- #
# finalize                                                                     #
# --------------------------------------------------------------------------- #


def _context_sidecar() -> dict:
    return {
        "material_index": {"cards": {_VENICE: "Venice Maritime Trade", _CHURCH: "Catholic Church"}},
        "tensions": [
            {
                "id": "tn:overextension",
                "phase": "loading",
                "rupture_signal": "convoy departures fall below twelve a season",
            }
        ],
    }


def test_finalize_splits_the_forecast_from_its_sidecar() -> None:
    text, sidecar = prediction.finalize(
        _sidecar_text(), pivot_year=1500, context_sidecar=_context_sidecar()
    )
    assert "```json" not in text
    assert sidecar["claim"] == _SIDECAR["claim"]
    assert sidecar["horizon"]["year"] == 1620
    assert sidecar["probability"]["value"] == 0.6
    assert sidecar["discriminator"].startswith("no chartered company")
    assert sidecar["shape"] == "dated"


def test_finalize_vouches_and_records_what_it_could_not() -> None:
    _, sidecar = prediction.finalize(
        _sidecar_text(), pivot_year=1500, context_sidecar=_context_sidecar()
    )
    assert sidecar["vouched_fraction"] > 0
    assert len(sidecar["claimed_not_vouched"]) == 1
    assert sidecar["dangling_couplings"][0]["target_id"] == "machine:invented-thing"


def test_an_ungradeable_forecast_says_so_in_the_open() -> None:
    """§15.4 — a prediction that cannot be graded is still material.

    It is returned, traced and labelled; nothing is suppressed.
    """
    text, sidecar = prediction.finalize(
        "Things will probably change somewhat.", pivot_year=1500
    )
    assert sidecar["falsifiable"] is False
    assert "NOT GRADEABLE AS STATED" in text
    assert "Things will probably change somewhat." in text
    assert sidecar["composer_sidecar_error"]


def test_a_missing_horizon_falls_back_to_the_pivot_and_says_it_is_derived() -> None:
    _, sidecar = prediction.finalize(
        'PREDICTION SIDECAR\n```json\n{"claim": "x", "discriminator": "y"}\n```',
        pivot_year=1963,
    )
    assert sidecar["horizon"]["year"] == 1963 + prediction.DEFAULT_HORIZON_OFFSET
    assert sidecar["horizon"]["source"] == "trunk_default"
    assert sidecar["horizon"]["stated"] is False


def test_finalize_is_pure_over_its_inputs() -> None:
    """§17.2: the sidecar must be rebuildable from a stored run."""
    args = dict(pivot_year=1500, context_sidecar=_context_sidecar())
    first = prediction.finalize(_sidecar_text(), **args)
    second = prediction.finalize(_sidecar_text(), **args)
    assert first == second


# --------------------------------------------------------------------------- #
# End to end through ask()                                                     #
# --------------------------------------------------------------------------- #


def _full_script() -> FakeAdapter:
    return FakeAdapter(
        [
            tool_turn("cards_active_at", {"year": 1500}, call_id="c1"),
            tool_turn("fetch_card_payload", {"id": _VENICE}, call_id="c2"),
            tool_turn("cite_machine", {"id": _VENICE, "year": 1500}, call_id="c3"),
            final_turn(_sidecar_text()),
        ]
    )


def _run(sandbox, conn, adapter, **kwargs):
    kwargs.setdefault("write_trace", False)
    return ask(
        "Standing in 1500, what becomes of Venetian maritime trade?",
        head="prediction",
        conn=conn,
        adapter=adapter,
        root=sandbox,
        **kwargs,
    )


def test_the_head_runs_end_to_end(sandbox, seeded_duckdb) -> None:
    result = _run(sandbox, seeded_duckdb, _full_script())
    assert result.head == "prediction"
    assert result.cited_card_ids == [_VENICE]
    assert result.sidecar["horizon"]["year"] == 1620
    assert result.sidecar["falsifiability"]["falsifiable"] in (True, False)
    assert "```json" not in result.text


def test_the_run_carries_an_atlas_view(sandbox, seeded_duckdb) -> None:
    """Plan §18.2 — every head output links back to the map."""
    result = _run(sandbox, seeded_duckdb, _full_script(), pivot_year=1500)
    view = result.sidecar["atlas_view"]
    assert view.startswith("/atlas/?")
    assert "y=1500" in view and _VENICE in view


def test_signals_are_vouched_against_cards_the_run_fetched(sandbox, seeded_duckdb) -> None:
    """A card pulled mid-run counts as material: the model saw it.

    Vouching only against the packed index would ignore half of what the run
    actually looked at (the pack-what-tools-cannot-reach / gather-what-they-can
    split the prophecy head established).
    """
    result = _run(sandbox, seeded_duckdb, _full_script())
    vouched = [s for s in result.sidecar["signals"] if s["vouched"]]
    assert any(_CHURCH in (s["vouched_by"] or "") for s in vouched)


def test_a_path_assembler_contributes_its_ontological_fields(
    sandbox, seeded_duckdb
) -> None:
    """A prediction walked with a grammar keeps the §16.2.4 provenance."""
    from prime_radiant.ontology import PathContextAssembler

    result = _run(
        sandbox,
        seeded_duckdb,
        _full_script(),
        context_assembler=PathContextAssembler("causal_chain", fallback_to_digest=True),
    )
    assert result.context_assembler == "path:causal_chain"
    assert "ontological_path" in result.sidecar
    assert result.sidecar["ontological_path"]["grammar"].startswith("causal_chain")


def test_the_trace_carries_the_whole_sidecar(sandbox, seeded_duckdb, tmp_path) -> None:
    """§17.2 — the four disclosure levels render from the trace file alone."""
    result = _run(
        sandbox, seeded_duckdb, _full_script(), write_trace=True, trace_dir=tmp_path / "t"
    )
    lines = [json.loads(line) for line in Path(result.trace_path).read_text().splitlines()]
    final = next(line for line in lines if line["record"] == "final")
    assert final["sidecar"]["claim"] == _SIDECAR["claim"]
    assert final["sidecar"]["mechanism"]["pathway"] == "substrate_jump"
