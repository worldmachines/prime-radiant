"""WS5 prophecy head (plan §10 + §15) — registers, sidecar, triggers, vault.

No network: every run drives :class:`~prime_radiant.reasoning.adapter.FakeAdapter`
against the synthetic in-memory corpus from ``tests/test_ontology_fixture.py``
(the one fixture that carries the WS1 ledger tables the head needs), with
``root`` pinned to ``tmp_path`` so config, digest artifacts, claim logs and
traces stay inside the sandbox.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import duckdb
import pytest

from prime_radiant.reasoning.adapter import FakeAdapter, final_turn, tool_turn
from prime_radiant.trunk.api import TrunkError, ask
from prime_radiant.trunk.heads import IMPLEMENTED_HEADS, get_head
from prime_radiant.trunk.prophecy import (
    PROPHECY_REGISTERS,
    ProphecyContextAssembler,
    Vocabulary,
    apply_vault_rule,
    build_window,
    era_at,
    finalize,
    parse_sidecar_block,
    prophecy_system_prompt,
    register_for_year,
    resolve_register,
    select_brief,
    verify_triggers,
    vouch_signal,
)
from tests.test_ontology_fixture import (  # noqa: F401 — fixtures + ids
    CHURCH,
    JSC,
    VENICE,
    build_ontology_db,
    ontology_db,
)

# Ledger ids from the fixture, so the tests read as prose.
_LOADING_TENSION = "tn:venice:0001"  # phase=loading
_RUPTURING_TENSION = "tn:catholic:0003"  # phase=rupturing
_MOVER = "pm:trade_volume:compounding"

_BASE_BRIEF = "brief:DM:trade_volume:compounding"
_ARMED_BRIEF = "brief:DM:armed-fixture"

#: Rupture signals as the fixture records them — the model quotes these.
_LOADING_SIGNAL = "The Doge is deposed by a papal interdict."
_RUPTURING_SIGNAL = "Open defiance of an interdict by a major republic."


@pytest.fixture
def sandbox(tmp_path, monkeypatch) -> Path:
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def prophecy_db():
    """The ontology corpus plus a brief whose ledger triggers are already armed.

    WS1 leaves ``currently_armed`` at ``None`` for every trigger it derives
    (nothing observes arming until WS2 salience lands), so a corpus built by
    the pipeline can only ever exercise the vault rule's *closed* side. This
    second brief supplies the open side.
    """
    conn = duckdb.connect(":memory:")
    try:
        build_ontology_db(conn)
        conn.execute(
            'INSERT INTO briefs ("id", "prime_movers", "tensions", "era_phase", '
            '"horizon_options", "question", "window", "trigger_conditions", '
            '"armed_fraction", "rank") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
            [
                _ARMED_BRIEF,
                json.dumps([_MOVER]),
                json.dumps([_LOADING_TENSION, _RUPTURING_TENSION]),
                "DM:dawn",
                json.dumps([10, 30]),
                "Venetian trade volume compounds while canon law goes brittle. "
                "What proper prophecies are suggested by this trend?",
                json.dumps(
                    {
                        "opening_signal": "An interdict is defied without consequence.",
                        "matched_intervention": "legitimacy repayment — visible "
                        "restitution or an explicit renewal of consent",
                        "closing_condition": "the paired tension resolves",
                        "counterfactual_discriminator": "compare against republics "
                        "carrying no papal exposure",
                    }
                ),
                json.dumps(
                    [
                        {
                            "condition": _LOADING_SIGNAL,
                            "kind": "rupture_signal",
                            "source": _LOADING_TENSION,
                            "currently_armed": True,
                        },
                        {
                            "condition": _RUPTURING_SIGNAL,
                            "kind": "rupture_signal",
                            "source": _RUPTURING_TENSION,
                            "currently_armed": True,
                        },
                    ]
                ),
                1.0,
                0,
            ],
        )
        yield conn
    finally:
        conn.close()


def _sidecar_block(**overrides: Any) -> str:
    payload: dict[str, Any] = {
        "trigger_conditions": [
            {"signal": _LOADING_SIGNAL, "threshold": "any single deposition",
             "currently_armed": False},
            {"signal": _RUPTURING_SIGNAL, "threshold": "one republic, once",
             "currently_armed": True},
            {"signal": "trade_volume doubles again inside forty years",
             "threshold": "2x the 1500 figure", "currently_armed": False},
        ],
        "window": {
            "opening_signal": "An interdict is defied and the galleys sail anyway.",
            "matched_intervention": "buy the legitimacy back before it is missed",
            "closing_condition": "the interdict is lifted or ignored by everyone",
            "counterfactual_discriminator": "watch a republic with no papal exposure",
        },
        "cited_prime_movers": [_MOVER],
        "cited_tensions": [_LOADING_TENSION],
        "negative_prophecy": False,
        "category_succession": None,
        "horizon_year": 1700,
        "tolerance_bands": "within two decades either way",
        "reflexivity_self_assessment": "tidal — it retunes priors, steers no one",
    }
    payload.update(overrides)
    return "PROPHECY SIDECAR\n```json\n" + json.dumps(payload, indent=2) + "\n```"


def _script(sidecar: str | None = None) -> FakeAdapter:
    """Gather two cards, then pronounce with markers and a sidecar block."""
    body = (
        "The Republic will not be undone by a rival fleet but by a bell it "
        f"stopped hearing. [cite_machine:{VENICE}] When the interdict is defied "
        "and the pepper still lands, the debt is already paid to someone else. "
        f"[cite_machine:{CHURCH}]"
    )
    if sidecar is None:
        sidecar = _sidecar_block()
    return FakeAdapter(
        [
            tool_turn("fetch_card_payload", {"card_id": VENICE}, call_id="c1"),
            tool_turn("cite_machine", {"id": VENICE, "year": 1650}, call_id="c2"),
            final_turn(f"{body}\n\n{sidecar}"),
        ]
    )


def _ask(sandbox: Path, conn, adapter=None, **kwargs):
    kwargs.setdefault("pivot_year", 1650)
    kwargs.setdefault(
        "context_assembler", ProphecyContextAssembler(brief_id=_ARMED_BRIEF)
    )
    return ask(
        "What is loading under Venetian trade?",
        head="prophecy",
        conn=conn,
        adapter=adapter or _script(),
        root=sandbox,
        **kwargs,
    )


# --------------------------------------------------------------------------- #
# The head is built                                                            #
# --------------------------------------------------------------------------- #


def test_prophecy_head_is_implemented() -> None:
    spec = get_head("prophecy")
    assert spec.implemented
    assert spec.missing_dependency is None
    assert spec.registers == PROPHECY_REGISTERS
    assert "prophecy" in IMPLEMENTED_HEADS
    # §17.2's contract: the fields the disclosure levels render from.
    assert {"trigger_conditions", "armed_fraction", "window", "brief"} <= set(
        spec.sidecar_fields
    )


def test_the_health_registry_offers_the_head_to_the_ui() -> None:
    """The inquiry UI builds its head menu from /api/health's registry."""
    from prime_radiant.trunk.heads import HEADS

    entry = {
        name: {"implemented": spec.implemented, "registers": list(spec.registers)}
        for name, spec in HEADS.items()
    }["prophecy"]
    assert entry["implemented"] is True
    assert entry["registers"] == list(PROPHECY_REGISTERS)


def test_prophecy_runs_end_to_end(sandbox, prophecy_db) -> None:
    result = _ask(sandbox, prophecy_db)

    assert result.head == "prophecy"
    assert result.stop_reason == "final"
    assert result.text.startswith("The Republic will not be undone")
    assert result.cited_card_ids == [VENICE, CHURCH]
    assert result.context_assembler == "prophecy:causal_chain"


# --------------------------------------------------------------------------- #
# Register selection (decision G)                                              #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("year", "expected"),
    [
        (900, "quatrain"),
        (1450, "quatrain"),
        (1500, "delphic"),
        (1650, "delphic"),
        (1800, "toffler"),
        (1999, "toffler"),
        (2000, "seldon"),
        (2026, "seldon"),
        (2100, "visionary"),
        (2400, "visionary"),
    ],
)
def test_register_for_year_partitions_all_time(year, expected) -> None:
    assert register_for_year(year) == expected


def test_mcluhan_is_never_a_default() -> None:
    """A probe is chosen, not fallen into."""
    assert "mcluhan" not in {register_for_year(y) for y in range(800, 2500, 7)}
    assert resolve_register("mcluhan", 1650) == "mcluhan"


def test_no_pivot_year_takes_the_register_of_the_present() -> None:
    assert register_for_year(None) == "seldon"


def test_explicit_register_beats_the_era_band() -> None:
    assert resolve_register("quatrain", 2026) == "quatrain"
    assert resolve_register(None, 2026) == "seldon"


def test_unknown_register_is_rejected() -> None:
    with pytest.raises(ValueError, match="unknown register"):
        resolve_register("cassandra", 1650)


def test_bad_register_is_rejected_by_ask(sandbox, prophecy_db) -> None:
    with pytest.raises(TrunkError, match="unknown register"):
        _ask(sandbox, prophecy_db, FakeAdapter([]), register="wanderer")


def test_sidecar_records_the_register_and_where_it_came_from(
    sandbox, prophecy_db
) -> None:
    default = _ask(sandbox, prophecy_db)
    assert default.sidecar["register"] == "delphic"  # 1650 → the era's register
    assert default.sidecar["register_source"] == "era_default"

    forced = _ask(sandbox, prophecy_db, register="quatrain")
    assert forced.sidecar["register"] == "quatrain"
    assert forced.sidecar["register_source"] == "explicit"


# --------------------------------------------------------------------------- #
# Prompt assembly                                                              #
# --------------------------------------------------------------------------- #


def test_prompt_carries_one_active_register_and_the_whole_menu() -> None:
    prompt = prophecy_system_prompt(register="quatrain", pivot_year=1450)

    assert "ACTIVE REGISTER — QUATRAIN (quatrain)" in prompt
    assert prompt.count("ACTIVE REGISTER") == 1
    for key in PROPHECY_REGISTERS:
        assert f"({key})" in prompt


def test_prompt_states_the_conditional_shape_and_the_sidecar_contract() -> None:
    prompt = prophecy_system_prompt(register="delphic", pivot_year=1650)

    assert "A prophecy here is **conditional**" in prompt
    assert "trigger set" in prompt
    assert "precisely wrong" in prompt
    assert "PROPHECY SIDECAR" in prompt and '"trigger_conditions"' in prompt
    assert "counterfactual_discriminator" in prompt
    assert "[cite_machine:machine:some-card-1650]" in prompt


def test_only_a_dating_register_may_date_its_claims() -> None:
    assert "may NOT date its claims" in prophecy_system_prompt(register="quatrain")
    assert "may date its claims" in prophecy_system_prompt(register="seldon")


def test_prompt_includes_the_hearer_when_given() -> None:
    prompt = prophecy_system_prompt(register="delphic", hearer="a Genoese factor")
    assert "a Genoese factor" in prompt and "Croesus property" in prompt
    assert "HEARER" not in prophecy_system_prompt(register="delphic")


def test_the_brief_and_the_path_reach_the_system_prompt(sandbox, prophecy_db) -> None:
    adapter = _script()
    _ask(sandbox, prophecy_db, adapter)
    system = adapter.received[0]["messages"][0]["content"]

    assert system.startswith("You are the PROPHECY head")
    assert "PROPHECY BRIEF — this is the question you answer" in system
    assert _MOVER in system and _LOADING_TENSION in system
    assert "WINDOW OF LEVERAGE" in system
    # The WS7 path is packed alongside the brief (§16.2.4).
    assert "ONTOLOGICAL PATH — causal_chain@v1" in system


# --------------------------------------------------------------------------- #
# Reading the composer's sidecar back                                          #
# --------------------------------------------------------------------------- #


def test_parse_sidecar_block_reads_a_fenced_block() -> None:
    parsed, prose, reason = parse_sidecar_block(
        "The bell stops.\n\n" + _sidecar_block()
    )
    assert reason is None
    assert prose == "The bell stops."
    assert len(parsed["trigger_conditions"]) == 3


def test_parse_sidecar_block_reads_an_unfenced_block_and_forgives_a_trailing_comma() -> None:
    raw = 'Prose.\n\n{"trigger_conditions": [{"signal": "x"},], "window": {}}'
    parsed, prose, reason = parse_sidecar_block(raw)
    assert reason is None and prose == "Prose."
    assert parsed["trigger_conditions"] == [{"signal": "x"}]


def test_parse_sidecar_block_reports_its_absence_rather_than_guessing() -> None:
    parsed, prose, reason = parse_sidecar_block("Only prose here.")
    assert parsed is None and prose == "Only prose here."
    assert "trigger_conditions" in reason


def test_the_sidecar_block_leaves_the_pronouncement(sandbox, prophecy_db) -> None:
    result = _ask(sandbox, prophecy_db)
    assert "PROPHECY SIDECAR" not in result.text
    assert "trigger_conditions" not in result.text
    assert result.sidecar["pronouncement"].endswith(f"[cite_machine:{CHURCH}]")


def test_an_unparsed_sidecar_falls_back_to_the_ledgers_own_triggers(
    sandbox, prophecy_db
) -> None:
    """A prophecy is anchored to conditions even when the composer emits none."""
    result = _ask(sandbox, prophecy_db, _script(sidecar="(no sidecar at all)"))

    assert result.sidecar["trigger_source"] == "brief_fallback"
    assert result.sidecar["composer_sidecar_error"]
    assert len(result.sidecar["trigger_conditions"]) == 2
    assert result.sidecar["precision"]["precisely_wrong"] is False


# --------------------------------------------------------------------------- #
# Trigger verification (§15.2 — verify reference, never truth)                 #
# --------------------------------------------------------------------------- #


def _vocabulary(**overrides: Any) -> Vocabulary:
    base: dict[str, Any] = {
        "prime_movers": ({"id": _MOVER, "var": "trade_volume"},),
        "tensions": (
            {
                "id": _LOADING_TENSION,
                "phase": "loading",
                "claim": "Venetian trade wealth outruns the legitimacy the Church can lend it.",
                "rupture_signal": _LOADING_SIGNAL,
            },
            {
                "id": _RUPTURING_TENSION,
                "phase": "rupturing",
                "claim": "Canon law still bears weight it no longer has the reach to carry.",
                "rupture_signal": _RUPTURING_SIGNAL,
            },
        ),
        "brief_triggers": (),
        "cards": {VENICE: "Venice maritime trade"},
    }
    base.update(overrides)
    return Vocabulary(**base)


def test_a_quoted_rupture_signal_is_vouched_by_its_tension() -> None:
    verdict = vouch_signal(
        "If the Doge is deposed by a papal interdict, the ledgers move first.",
        _vocabulary(),
    )
    assert verdict["vouched"] and verdict["vouched_by"] == f"tension:{_LOADING_TENSION}"


def test_a_rupturing_tension_arms_and_a_loading_one_does_not() -> None:
    loading = vouch_signal(_LOADING_SIGNAL, _vocabulary())
    rupturing = vouch_signal(_RUPTURING_SIGNAL, _vocabulary())

    assert loading["armed"] is False
    assert rupturing["armed"] is True
    assert rupturing["armed_by"].startswith("tension_phase:rupturing")


def test_a_prime_mover_variable_and_a_card_id_both_vouch() -> None:
    assert vouch_signal("trade_volume doubles again", _vocabulary())["vouched_by"] == (
        f"prime_mover:{_MOVER}"
    )
    assert vouch_signal(f"the fleet of {VENICE} halves", _vocabulary())[
        "vouched_by"
    ] == f"card:{VENICE}"


def test_an_unvouched_signal_is_recorded_not_dropped() -> None:
    triggers, unvouched = verify_triggers(
        [
            {"signal": _RUPTURING_SIGNAL, "currently_armed": False},
            {"signal": "the moon brokers withdraw their liquidity", "currently_armed": True},
        ],
        _vocabulary(),
    )
    assert len(triggers) == 2  # kept
    assert triggers[1]["vouched"] is False
    assert len(unvouched) == 1
    assert "moon brokers" in unvouched[0]["signal"]


def test_the_models_arming_claim_never_becomes_the_armed_fraction() -> None:
    """§15.2: the trunk cannot observe arming, so a claim stays a claim."""
    _text, sidecar = finalize(
        _sidecar_block(
            trigger_conditions=[
                {"signal": _LOADING_SIGNAL, "currently_armed": True},
                {"signal": "trade_volume doubles", "currently_armed": True},
            ]
        ),
        context_sidecar={
            "prime_movers": list(_vocabulary().prime_movers),
            "tensions": list(_vocabulary().tensions),
        },
        register="delphic",
    )
    assert sidecar["claimed_armed_fraction"] == 1.0
    assert sidecar["armed_fraction"] == 0.0  # loading tension; nothing corpus-backed
    assert sidecar["published"] is False


def test_a_ledger_trigger_already_armed_carries_its_arming(sandbox, prophecy_db) -> None:
    result = _ask(sandbox, prophecy_db)
    quoted = next(
        t for t in result.sidecar["trigger_conditions"] if t["signal"] == _LOADING_SIGNAL
    )
    assert quoted["vouched_by"].startswith("brief_trigger:")
    assert quoted["currently_armed"] is True


# --------------------------------------------------------------------------- #
# The window (§15.1)                                                           #
# --------------------------------------------------------------------------- #


def test_the_window_prefers_the_composer_and_falls_back_to_the_brief() -> None:
    window, provenance = build_window(
        {"opening_signal": "the galleys sail anyway"},
        {
            "opening_signal": "an interdict is defied",
            "closing_condition": "the tension resolves",
        },
    )
    assert window["opening_signal"] == "the galleys sail anyway"
    assert provenance["opening_signal"] == "composer"
    assert window["closing_condition"] == "the tension resolves"
    assert provenance["closing_condition"] == "brief"
    assert window["counterfactual_discriminator"] is None
    assert provenance["counterfactual_discriminator"] == "missing"


def test_a_missing_discriminator_fails_the_precision_check(sandbox, prophecy_db) -> None:
    block = _sidecar_block(
        window={"opening_signal": "an interdict is defied"},
    )
    result = _ask(sandbox, prophecy_db, _script(sidecar=block))
    # The brief supplies the discriminator the composer omitted, so precision
    # holds — that is the point of the fallback.
    assert result.sidecar["window"]["counterfactual_discriminator"]
    assert result.sidecar["window_provenance"]["counterfactual_discriminator"] == "brief"
    assert result.sidecar["precision"]["precisely_wrong"] is True


def test_precision_fails_without_a_discriminator_anywhere() -> None:
    _text, sidecar = finalize(
        _sidecar_block(window={"opening_signal": "something happens"}),
        context_sidecar={"tensions": list(_vocabulary().tensions)},
        register="delphic",
    )
    assert sidecar["precision"]["precisely_wrong"] is False
    assert any(
        "counterfactual discriminator" in failure
        for failure in sidecar["precision"]["failures"]
    )


# --------------------------------------------------------------------------- #
# The vault rule (§15.2) and failure as material (§15.4)                       #
# --------------------------------------------------------------------------- #


def test_vault_opens_at_or_above_the_threshold() -> None:
    triggers = [{"currently_armed": True}] * 4 + [{"currently_armed": False}]
    verdict = apply_vault_rule(
        triggers=triggers, armed_fraction=0.8, threshold=0.8, shape="conditional"
    )
    assert verdict["published"] is True
    assert verdict["gap"] == 0.0
    assert "the vault opens" in verdict["reason"]


def test_vault_stays_shut_below_the_threshold() -> None:
    verdict = apply_vault_rule(
        triggers=[{"currently_armed": True}, {"currently_armed": False}],
        armed_fraction=0.5,
        threshold=0.8,
        shape="conditional",
    )
    assert verdict["published"] is False
    assert verdict["gap"] == pytest.approx(0.3)


def test_an_empty_trigger_set_never_publishes() -> None:
    verdict = apply_vault_rule(
        triggers=[], armed_fraction=0.0, threshold=0.8, shape="conditional"
    )
    assert verdict["published"] is False
    assert "nothing can arm" in verdict["reason"]


def test_an_unarmed_prophecy_says_so_in_its_own_text(sandbox, prophecy_db) -> None:
    """§15.4 — a watchlist that reads like a prediction is the failure mode."""
    block = _sidecar_block(
        trigger_conditions=[
            {"signal": "trade_volume doubles again", "threshold": "2x", "currently_armed": True},
            {"signal": _LOADING_SIGNAL, "threshold": "once", "currently_armed": True},
            {"signal": "the moon brokers withdraw", "threshold": "any", "currently_armed": True},
        ]
    )
    result = _ask(sandbox, prophecy_db, _script(sidecar=block))

    assert result.sidecar["published"] is False
    assert "WATCHLIST, NOT A PREDICTION" in result.text
    assert result.sidecar["publication"]["notice"] in result.text
    assert result.sidecar["publication"]["gap"] > 0


def test_a_fully_armed_prophecy_publishes_and_carries_no_notice(
    sandbox, prophecy_db
) -> None:
    block = _sidecar_block(
        trigger_conditions=[
            {"signal": _LOADING_SIGNAL, "threshold": "one deposition", "currently_armed": False},
            {"signal": _RUPTURING_SIGNAL, "threshold": "one republic", "currently_armed": False},
        ]
    )
    result = _ask(sandbox, prophecy_db, _script(sidecar=block))

    # Both quote ledger triggers the fixture brief marks armed.
    assert result.sidecar["armed_fraction"] == 1.0
    assert result.sidecar["published"] is True
    assert "WATCHLIST" not in result.text
    assert result.sidecar["publication"]["notice"] is None


def test_the_threshold_is_configuration_not_a_constant(tmp_path) -> None:
    from prime_radiant.trunk import config as trunk_config

    (tmp_path / "conf" / "base").mkdir(parents=True)
    (tmp_path / "conf" / "base" / "parameters.yml").write_text(
        "prophecy:\n  publish_threshold: 0.25\n", encoding="utf-8"
    )
    assert trunk_config.publish_threshold(tmp_path) == 0.25
    # A checkout with no conf/ still answers with the ledger's own default.
    assert trunk_config.publish_threshold(tmp_path / "nowhere") == 0.8


# --------------------------------------------------------------------------- #
# Brief selection + material (§15.3 — briefs, not coordinates)                 #
# --------------------------------------------------------------------------- #


def test_era_is_read_off_the_corpus(prophecy_db) -> None:
    assert era_at(prophecy_db, 1300) == "MM"
    assert era_at(prophecy_db, 1650) == "DM"  # contested year → the later era
    assert era_at(prophecy_db, None) is None


def test_select_brief_prefers_one_the_path_also_walked() -> None:
    briefs = [
        {"id": "b:1", "rank": 1, "era_phase": "DM:dawn", "prime_movers": ["pm:x"], "tensions": []},
        {"id": "b:2", "rank": 2, "era_phase": "DM:dawn", "prime_movers": ["pm:y"], "tensions": []},
    ]
    aligned, why = select_brief(briefs, era="DM", walked_movers={"pm:y"})
    assert aligned["id"] == "b:2" and why["aligned_with_path"] is True

    ranked, why = select_brief(briefs, era="DM", walked_movers={"pm:zzz"})
    assert ranked["id"] == "b:1" and why["aligned_with_path"] is False

    fallback, why = select_brief(briefs, era="LM")
    assert fallback["id"] == "b:1" and "no brief for era" in why["reason"]


def test_the_sidecar_carries_the_brief_and_its_ledger_material(
    sandbox, prophecy_db
) -> None:
    sidecar = _ask(sandbox, prophecy_db).sidecar

    assert sidecar["brief"]["id"] == _ARMED_BRIEF
    assert sidecar["brief"]["era_phase"] == "DM:dawn"
    assert _MOVER in {m["id"] for m in sidecar["prime_movers"]}
    tension_ids = {t["id"] for t in sidecar["tensions"]}
    assert {_LOADING_TENSION, _RUPTURING_TENSION} <= tension_ids
    # Path-walked ledger rows travel too, flagged for where they came from.
    assert all("in_brief" in t for t in sidecar["tensions"])


def test_a_corpus_with_no_ledger_still_answers(sandbox) -> None:
    """Degradation, not a crash: no brief, no triggers, nothing published."""
    conn = duckdb.connect(":memory:")
    try:
        build_ontology_db(conn, with_ledger=False)
        result = _ask(
            sandbox,
            conn,
            context_assembler=ProphecyContextAssembler(),
        )
    finally:
        conn.close()

    assert result.text
    assert result.sidecar["brief"] is None
    assert result.sidecar["published"] is False


# --------------------------------------------------------------------------- #
# §18.2 — the Atlas view, and §17.2's "without re-running anything"            #
# --------------------------------------------------------------------------- #


def test_atlas_view_points_at_the_walked_constellation(sandbox, prophecy_db) -> None:
    result = _ask(sandbox, prophecy_db)
    view = result.sidecar["atlas_view"]

    assert view.startswith("/atlas/?")
    assert "y=1650" in view
    assert "grammar=causal_chain%40v1" in view
    bound = result.sidecar["ontological_path"]["bound_nodes"]
    assert bound and bound[0] in view


def test_the_whole_sidecar_survives_the_trace(sandbox, prophecy_db) -> None:
    result = _ask(sandbox, prophecy_db)
    rows = [
        json.loads(line)
        for line in Path(result.trace_path).read_text(encoding="utf-8").splitlines()
    ]
    final = next(row for row in rows if row["record"] == "final")

    for key in ("trigger_conditions", "armed_fraction", "window", "publication", "brief"):
        assert key in final["sidecar"]
    assert final["sidecar"]["atlas_view"] == result.sidecar["atlas_view"]
