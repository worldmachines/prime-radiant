"""WS6 — panels of priors (plan §11).

Every test drives :class:`~prime_radiant.reasoning.adapter.FakeAdapter`
against the in-memory ``seeded_duckdb`` fixture: a panel of N lenses is N+1
model calls, and none of them may be real (see the network guard in
``tests/conftest.py``).

What is under test, in order: the lens registry and its prompts; how a lens
conditions a head's system prompt; the panel's budget cap; the end-to-end
shape of a panel run; the faithfulness pass that checks the synthesist
against the runs it claims to be summarising; and the HTTP surface.
"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from prime_radiant.reasoning.adapter import FakeAdapter, final_turn, tool_turn
from prime_radiant.trunk import panel as panel_mod
from prime_radiant.trunk.api import TrunkError, ask
from prime_radiant.trunk.config import panel_config, project_root
from prime_radiant.trunk.heads import HEADS
from prime_radiant.trunk.panel import (
    LENSES,
    Lens,
    LensRun,
    PanelError,
    attribute_position,
    lens_conditioned_prompt,
    parse_panel_block,
    resolve_lens,
    resolve_panel,
    run_panel,
    verify_panel,
)

_VENICE = "machine:venice-1500-maritime-trade"
_CHURCH = "machine:catholic-church"

_QUESTION = "What ends the platform economy?"


@pytest.fixture
def sandbox(tmp_path, monkeypatch) -> Path:
    """Isolate cwd (cite_* claim log) and project root (config + traces)."""
    monkeypatch.chdir(tmp_path)
    return tmp_path


# --- the lens registry ------------------------------------------------------ #


def test_every_lens_has_a_prompt_on_disk() -> None:
    for lens in LENSES.values():
        path = project_root() / lens.prompt_source
        assert path.is_file(), f"{lens.key}: {lens.prompt_source} missing"
        assert lens.load_prompt().startswith("THE ")


def test_every_lens_prompt_demands_its_own_discriminator() -> None:
    """The synthesist's discriminators are only as good as this section.

    Each lens is asked to close by naming the observable that would show it
    wrong; the branch extraction then has real material to pull from rather
    than having to invent a test.
    """
    for lens in LENSES.values():
        body = lens.load_prompt()
        assert "WHAT WOULD SHOW ME WRONG:" in body, lens.key
        # A lens is a prior, not a licence to freelance: each says what it
        # may not decide, so the panel's divergences stay real.
        assert "MAY NOT DO" in body, lens.key


def test_lenses_resolve_by_key_and_by_alias() -> None:
    assert resolve_lens("material").key == "material"
    assert resolve_lens(" MATERIAL ").key == "material"
    # Plan §11 named its lenses after thinkers; those names still land.
    assert resolve_lens("latourian").key == "mediational"
    assert resolve_lens("braudelian").key == "positional"
    assert resolve_lens("rao-ist").key == "insurgent"


def test_an_unknown_lens_lists_what_is_registered() -> None:
    with pytest.raises(PanelError, match="unknown lens"):
        resolve_lens("astrological")


def test_a_missing_prompt_file_fails_closed(tmp_path) -> None:
    lens = Lens(
        key="ghost",
        title="The ghost lens",
        prior="…",
        lineage="…",
        prompt_source="nowhere/ghost.md",
    )
    with pytest.raises(PanelError, match="ghost.md is missing"):
        lens.load_prompt(root=tmp_path)


# --- panel resolution + the budget cap -------------------------------------- #


def test_a_panel_dedupes_repeated_lenses() -> None:
    lenses = resolve_panel(["material", "material", "institutional"])
    assert [lens.key for lens in lenses] == ["material", "institutional"]


def test_a_panel_of_one_is_refused() -> None:
    with pytest.raises(PanelError, match="at least 2 distinct lenses"):
        resolve_panel(["material", "material"])


def test_the_cap_is_enforced_and_states_the_cost() -> None:
    five = ["material", "institutional", "insurgent", "cyclical", "positional"]
    with pytest.raises(PanelError) as excinfo:
        resolve_panel(five, max_lenses=4)
    message = str(excinfo.value)
    assert "panel.max_lenses=4" in message
    # The refusal names what the request would have cost — N legs + synthesis.
    assert "6 model calls" in message


def test_the_cap_default_is_four_and_configurable(tmp_path) -> None:
    assert panel_config()["max_lenses"] == 4
    (tmp_path / "conf" / "base").mkdir(parents=True)
    (tmp_path / "conf" / "base" / "parameters.yml").write_text(
        "panel:\n  max_lenses: 2\n", encoding="utf-8"
    )
    assert panel_config(tmp_path)["max_lenses"] == 2


def test_a_bad_config_value_falls_back_to_the_default(tmp_path) -> None:
    (tmp_path / "conf" / "base").mkdir(parents=True)
    (tmp_path / "conf" / "base" / "parameters.yml").write_text(
        "panel:\n  max_lenses: many\n", encoding="utf-8"
    )
    assert panel_config(tmp_path)["max_lenses"] == panel_mod.DEFAULT_MAX_LENSES


# --- lens conditioning of a head prompt ------------------------------------- #


def test_the_lens_block_goes_after_the_head_prompt() -> None:
    conditioned = lens_conditioned_prompt("HEAD PROMPT\n\nCORPUS INDEX", LENSES["material"])
    assert conditioned.startswith("HEAD PROMPT")
    assert conditioned.index("CORPUS INDEX") < conditioned.index("THE LENS YOU REASON THROUGH")
    assert "energy" in conditioned.lower()


def test_a_lens_run_is_told_its_turn_budget() -> None:
    """A leg blind to its budget spends every turn gathering and answers nothing."""
    one_turn = lens_conditioned_prompt(
        "HEAD PROMPT", LENSES["material"], max_turns=1
    )
    assert "exactly ONE turn" in one_turn and "Do not call tools" in one_turn

    four_turns = lens_conditioned_prompt(
        "HEAD PROMPT", LENSES["material"], max_turns=4
    )
    assert "4 turns" in four_turns and "at most 3 of them may end in tool calls" in four_turns

    assert "TURN BUDGET" not in lens_conditioned_prompt("HEAD PROMPT", LENSES["material"])


def test_a_single_lens_run_carries_its_prior_into_the_prompt(sandbox, seeded_duckdb) -> None:
    adapter = FakeAdapter([final_turn("Energy decides it.")])
    result = ask(
        _QUESTION, conn=seeded_duckdb, adapter=adapter, root=sandbox, lens="material"
    )

    system = adapter.received[0]["messages"][0]["content"]
    assert "You are the QUERY head" in system
    assert "THE LENS YOU REASON THROUGH — THE MATERIAL LENS" in system
    # The run's own turn budget travels with the lens.
    assert "YOUR TURN BUDGET" in system
    # The head, the tools and the corpus are untouched by the lens.
    assert len(adapter.received[0]["tools"]) == 17
    assert result.sidecar["lens"]["key"] == "material"
    assert result.sidecar["lens"]["prior"].startswith("Energy and matter decide")


def test_lens_and_panel_are_mutually_exclusive(sandbox, seeded_duckdb) -> None:
    with pytest.raises(TrunkError, match="mutually exclusive"):
        ask(
            _QUESTION,
            conn=seeded_duckdb,
            adapter=FakeAdapter([]),
            root=sandbox,
            lens="material",
            panel=["material", "institutional"],
        )


def test_every_head_declares_that_it_takes_a_panel() -> None:
    """WS6 crosses a head with lenses without changing the head."""
    for name, spec in HEADS.items():
        if spec.implemented:
            assert "panel" in spec.accepts, name


# --- the end-to-end panel run ----------------------------------------------- #

_MATERIAL_ANSWER = (
    "Cheap energy built it. The datacentre power draw is the binding "
    f"constraint on the platform economy [cite_machine:{_VENICE}], and when "
    "electricity prices double the advertising-funded model stops clearing."
)
_INSTITUTIONAL_ANSWER = (
    "The charter decides it. The platform economy ends when the succession "
    f"rule for its rents is rewritten by statute [cite_machine:{_CHURCH}], "
    "not when its costs move."
)

_SYNTHESIS = """\
Both lenses concede that the platform economy does not end on its own.

They part company over what does end it.

PANEL SIDECAR

```json
{
  "consensus": [
    {"point": "The platform economy does not end on its own",
     "lenses": ["material", "institutional"]}
  ],
  "branches": [
    {
      "question_point": "What ends the platform economy?",
      "positions": [
        {"lens": "material",
         "claim": "Energy prices end it once they cross the advertising margin",
         "quote": "The datacentre power draw is the binding constraint",
         "cited": ["%(venice)s"]},
        {"lens": "institutional",
         "claim": "A rewritten succession rule ends it",
         "quote": "the succession rule for its rents is rewritten by statute",
         "cited": ["%(church)s", "machine:not-in-that-run"]}
      ],
      "discriminator": "Datacentre electricity price doubling before 2035 with no statute passed"
    }
  ]
}
```
""" % {"venice": _VENICE, "church": _CHURCH}


def _panel_script() -> FakeAdapter:
    """Two legs (one tool call + one answer each), then the synthesis call."""
    return FakeAdapter(
        [
            tool_turn("cards_active_at", {"year": 1500}, call_id="m1"),
            final_turn(_MATERIAL_ANSWER),
            tool_turn("query_neighbors", {"card_id": _CHURCH}, call_id="i1"),
            final_turn(_INSTITUTIONAL_ANSWER),
            final_turn(_SYNTHESIS),
        ]
    )


@pytest.fixture
def panel_result(sandbox, seeded_duckdb):
    adapter = _panel_script()
    result = ask(
        _QUESTION,
        conn=seeded_duckdb,
        adapter=adapter,
        root=sandbox,
        panel=["material", "institutional"],
    )
    return result, adapter


def test_a_panel_costs_one_call_per_lens_plus_the_synthesis(panel_result) -> None:
    result, adapter = panel_result
    # 2 legs × 2 turns + 1 synthesis.
    assert len(adapter.received) == 5
    assert adapter.remaining == 0
    assert result.sidecar["panel"]["cost"] == {
        "lens_runs": 2,
        "model_calls": 5,
        "lens_turns": 4,
        "synthesis_calls": 1,
        "max_lenses": 4,
    }
    assert result.turn_count == 5


def test_each_leg_saw_its_own_lens_and_the_same_head(panel_result) -> None:
    _, adapter = panel_result
    first_leg = adapter.received[0]["messages"][0]["content"]
    second_leg = adapter.received[2]["messages"][0]["content"]
    assert "THE MATERIAL LENS" in first_leg
    assert "THE INSTITUTIONAL LENS" in second_leg
    assert "THE MATERIAL LENS" not in second_leg
    assert "You are the QUERY head" in first_leg
    assert "You are the QUERY head" in second_leg


def test_the_synthesis_call_gets_the_answers_and_no_tools(panel_result) -> None:
    _, adapter = panel_result
    synthesis = adapter.received[-1]
    assert synthesis["tools"] == []
    user = synthesis["messages"][1]["content"]
    assert "LENS: material" in user and "LENS: institutional" in user
    assert "binding constraint" in user and "rewritten by statute" in user
    assert _QUESTION in user


def test_the_panel_answer_is_the_synthesis_without_its_block(panel_result) -> None:
    result, _ = panel_result
    assert result.text.startswith("Both lenses concede")
    assert "PANEL SIDECAR" not in result.text
    assert "```" not in result.text


def test_the_branch_map_names_which_lens_says_what(panel_result) -> None:
    result, _ = panel_result
    (branch,) = result.sidecar["panel"]["branches"]

    assert branch["question_point"] == "What ends the platform economy?"
    assert branch["is_divergence"] is True
    assert branch["has_discriminator"] is True
    assert "2035" in branch["discriminator"]
    assert [p["lens"] for p in branch["positions"]] == ["material", "institutional"]


def test_positions_are_verified_against_the_runs_that_made_them(panel_result) -> None:
    result, _ = panel_result
    positions = result.sidecar["panel"]["branches"][0]["positions"]

    # Both quotes were copied verbatim out of their own lens's answer.
    assert [p["attribution"] for p in positions] == ["quoted", "quoted"]
    # A card id the institutional run never cited is rejected, not kept.
    assert positions[1]["cited"] == [_CHURCH]
    assert positions[1]["cited_rejected"] == ["machine:not-in-that-run"]
    assert result.sidecar["panel"]["faithfulness"]["cited_rejected"] == [
        "machine:not-in-that-run"
    ]


def test_consensus_is_checked_against_the_lens_texts(panel_result) -> None:
    result, _ = panel_result
    (point,) = result.sidecar["panel"]["consensus"]
    assert point["attribution"] == "supported"
    assert point["support"] == ["material", "institutional"]


def test_per_lens_records_carry_each_answer_and_its_provenance(panel_result) -> None:
    result, _ = panel_result
    per_lens = result.sidecar["panel"]["per_lens"]

    assert set(per_lens) == {"material", "institutional"}
    material = per_lens["material"]
    assert material["text"] == _MATERIAL_ANSWER
    assert material["cited_card_ids"] == [_VENICE]
    assert material["prior"].startswith("Energy and matter decide")
    assert material["atlas_view"].startswith("/atlas/?")
    assert Path(material["trace_path"]).is_file()
    assert material["trace_id"] and material["tool_calls"] == 1


def test_the_panel_citations_are_the_union_of_the_legs(panel_result) -> None:
    result, _ = panel_result
    assert result.cited_card_ids == [_VENICE, _CHURCH]


def test_the_combined_atlas_view_is_the_union_of_the_lens_views(panel_result) -> None:
    result, _ = panel_result
    view = result.sidecar["atlas_view"]
    assert _VENICE in view and _CHURCH in view
    per_lens = result.sidecar["panel"]["per_lens"]
    assert _CHURCH not in per_lens["material"]["atlas_view"]


def test_the_merged_trace_says_which_lens_made_each_call(panel_result) -> None:
    result, _ = panel_result
    assert [(r.name, r.lens) for r in result.trace] == [
        ("cards_active_at", "material"),
        ("query_neighbors", "institutional"),
    ]


def test_the_panel_writes_its_own_trace_alongside_the_legs(panel_result, sandbox) -> None:
    result, _ = panel_result
    records = [
        json.loads(line)
        for line in Path(result.trace_path).read_text(encoding="utf-8").splitlines()
    ]
    kinds = [r["record"] for r in records]
    assert kinds[0] == "meta" and kinds[-1] == "final"
    assistant = [r for r in records if r["record"] == "assistant"]
    # Two lens answers plus the synthesis, each attributable.
    assert [r["lens"] for r in assistant] == ["material", "institutional", None]
    assert records[-1]["sidecar"]["panel"]["lenses"][0]["key"] == "material"
    # Three trace files in all: one per leg, one for the panel.
    traces = list((sandbox / "data" / "08_reporting" / "traces").glob("*.jsonl"))
    assert len(traces) == 3


def test_the_panel_points_at_the_legs_claim_logs_not_its_own(panel_result) -> None:
    result, _ = panel_result
    # The panel dispatched no cite_* calls itself, so it claims no log file.
    assert result.sidecar["citation_log"] is None
    assert len(result.sidecar["citation_logs"]) == 2


def test_an_over_cap_panel_is_refused_by_ask(sandbox, seeded_duckdb) -> None:
    with pytest.raises(TrunkError, match="panel.max_lenses=4"):
        ask(
            _QUESTION,
            conn=seeded_duckdb,
            adapter=FakeAdapter([]),
            root=sandbox,
            panel=["material", "institutional", "insurgent", "cyclical", "positional"],
        )


def test_an_unknown_lens_is_refused_before_any_call(sandbox, seeded_duckdb) -> None:
    adapter = FakeAdapter([])
    with pytest.raises(TrunkError, match="unknown lens"):
        ask(
            _QUESTION,
            conn=seeded_duckdb,
            adapter=adapter,
            root=sandbox,
            panel=["material", "vibes"],
        )
    assert adapter.received == []


def test_a_panel_result_cannot_be_sealed(sandbox, seeded_duckdb) -> None:
    with pytest.raises(TrunkError, match="cannot be sealed"):
        ask(
            _QUESTION,
            conn=seeded_duckdb,
            adapter=FakeAdapter([]),
            root=sandbox,
            head="prophecy",
            panel=["material", "institutional"],
            seal=True,
        )


# --- degraded runs ---------------------------------------------------------- #


def _leg(key: str, text: str, cited: list[str] | None = None) -> LensRun:
    return LensRun(
        lens=LENSES[key],
        result=SimpleNamespace(
            text=text,
            cited_card_ids=cited or [],
            trace=[],
            trace_id="t",
            trace_path=None,
            turn_count=1,
            stop_reason="final",
            sidecar={},
        ),
    )


def test_one_failed_leg_does_not_lose_the_others(sandbox) -> None:
    def leg_ask(lens):
        if lens.key == "insurgent":
            raise RuntimeError("read timed out")
        return _leg(lens.key, f"{lens.key} says the corpus is quiet.").result

    outcome = run_panel(
        _QUESTION,
        head="query",
        lenses=resolve_panel(["material", "institutional", "insurgent"]),
        leg_ask=leg_ask,
        synthesize=lambda messages: "no divergence found",
    )
    assert [entry["lens"] for entry in outcome.panel_sidecar["failed_lenses"]] == [
        "insurgent"
    ]
    assert set(outcome.panel_sidecar["per_lens"]) == {"material", "institutional"}


def test_a_leg_that_ran_out_of_turns_is_not_fed_to_the_synthesist() -> None:
    """Found live (2026-08-10): the trunk's "no final answer" placeholder went
    to the synthesist as though it were the lens speaking."""
    seen: dict = {}

    def leg_ask(lens):
        result = _leg(lens.key, f"{lens.key} answers.").result
        if lens.key == "material":
            result.text = "The head produced no final answer within 1 turns."
            result.stop_reason = "max_turns"
            result.trace = [object()]
            result.trace_path = "/traces/material.jsonl"
        return result

    def synthesize(messages):
        seen["user"] = messages[1]["content"]
        return "no block"

    outcome = run_panel(
        _QUESTION,
        head="query",
        lenses=resolve_panel(["material", "institutional", "insurgent"]),
        leg_ask=leg_ask,
        synthesize=synthesize,
    )
    (failure,) = outcome.panel_sidecar["failed_lenses"]
    assert failure["lens"] == "material"
    assert "produced no answer" in failure["error"] and "max_turns" in failure["error"]
    # The leg's work is still findable — it failed, it was not erased.
    assert failure["trace_path"] == "/traces/material.jsonl"
    assert "no final answer" not in seen["user"]
    assert "LENS: material" not in seen["user"]


def test_too_few_surviving_legs_is_a_failed_panel() -> None:
    def leg_ask(lens):
        raise RuntimeError("read timed out")

    with pytest.raises(PanelError, match="completed lens runs"):
        run_panel(
            _QUESTION,
            head="query",
            lenses=resolve_panel(["material", "institutional"]),
            leg_ask=leg_ask,
            synthesize=lambda messages: "",
        )


def test_an_unparsed_synthesis_block_is_recorded_not_guessed_at() -> None:
    outcome = run_panel(
        _QUESTION,
        head="query",
        lenses=resolve_panel(["material", "institutional"]),
        leg_ask=lambda lens: _leg(lens.key, f"{lens.key} answer").result,
        synthesize=lambda messages: "They disagree about everything, in prose only.",
    )
    assert outcome.panel_sidecar["synthesis"]["parse_error"]
    assert outcome.panel_sidecar["branches"] == []
    assert outcome.stop_reason == "synthesis_unparsed"
    # The prose survives — a failed structured half does not delete the answer.
    assert outcome.text.startswith("They disagree")


# --- block parsing ---------------------------------------------------------- #


def test_a_bare_block_is_found_without_the_fence() -> None:
    parsed, prose, reason = parse_panel_block(
        'Prose first.\n\nPANEL SIDECAR\n{"consensus": [], "branches": []}'
    )
    assert reason is None and parsed == {"consensus": [], "branches": []}
    assert prose == "Prose first."


def test_a_trailing_comma_is_forgiven() -> None:
    parsed, _, reason = parse_panel_block(
        'PANEL SIDECAR\n```json\n{"branches": [],}\n```'
    )
    assert reason is None and parsed == {"branches": []}


def test_a_missing_block_names_the_failure() -> None:
    parsed, prose, reason = parse_panel_block("Just prose, no block.")
    assert parsed is None and prose == "Just prose, no block."
    assert "branches" in reason


# --- faithfulness ----------------------------------------------------------- #


def test_a_verbatim_quote_is_told_from_a_paraphrase() -> None:
    legs = [
        _leg("material", "The datacentre power draw is the binding constraint here."),
        _leg("institutional", "The charter's succession rule is rewritten by statute."),
    ]
    quoted = attribute_position(
        {
            "lens": "material",
            "claim": "energy decides",
            "quote": "The datacentre power draw is the binding constraint",
        },
        legs,
    )
    paraphrased = attribute_position(
        {
            "lens": "material",
            "claim": "the datacentre power draw is the constraint that binds",
        },
        legs,
    )
    assert quoted["attribution"] == "quoted"
    assert paraphrased["attribution"] == "paraphrase"


def test_a_claim_put_in_the_wrong_lens_mouth_is_caught() -> None:
    legs = [
        _leg("material", "The datacentre power draw is the binding constraint."),
        _leg("institutional", "The charter's succession rule is rewritten by statute."),
    ]
    verdict = attribute_position(
        {"lens": "material", "claim": "the charter succession rule is rewritten by statute"},
        legs,
    )
    assert verdict["attribution"] == "misattributed"
    assert verdict["supported_by"] == ["institutional"]


def test_pure_synthesis_is_marked_not_dropped() -> None:
    legs = [_leg("material", "Energy decides."), _leg("institutional", "Rules decide.")]
    verdict = attribute_position(
        {"lens": "material", "claim": "Norwegian shipping subsidies collapse in 2041"},
        legs,
    )
    assert verdict["attribution"] == "unattributable"
    assert verdict["claim"]  # kept, with its verdict attached


def test_a_position_naming_a_lens_that_did_not_run_is_flagged() -> None:
    legs = [_leg("material", "Energy decides."), _leg("institutional", "Rules decide.")]
    verdict = attribute_position({"lens": "cyclical", "claim": "Energy decides."}, legs)
    assert verdict["attribution"] == "unknown_lens"


def test_a_one_sided_branch_is_not_a_divergence() -> None:
    legs = [_leg("material", "Energy decides."), _leg("institutional", "Rules decide.")]
    _, branches, faithfulness = verify_panel(
        {
            "branches": [
                {
                    "question_point": "What decides?",
                    "positions": [{"lens": "material", "claim": "Energy decides."}],
                    "discriminator": "short",
                }
            ]
        },
        legs,
    )
    assert branches[0]["is_divergence"] is False
    assert branches[0]["has_discriminator"] is False
    assert faithfulness["branches_that_diverge"] == 0


def test_consensus_no_lens_supports_is_labelled_synthesis_only() -> None:
    legs = [_leg("material", "Energy decides."), _leg("institutional", "Rules decide.")]
    consensus, _, faithfulness = verify_panel(
        {"consensus": [{"point": "Venetian galley construction peaked in 1450"}]}, legs
    )
    assert consensus[0]["attribution"] == "synthesis_only"
    assert faithfulness["consensus_synthesis_only"] == 1


# --- the HTTP surface ------------------------------------------------------- #


def test_the_server_accepts_a_panel_as_a_list_or_a_string() -> None:
    from prime_radiant.trunk.server import parse_ask_request

    as_list = parse_ask_request({"question": "q", "panel": ["material", "insurgent"]})
    as_string = parse_ask_request({"question": "q", "panel": "material, insurgent"})
    assert as_list["panel"] == as_string["panel"] == ["material", "insurgent"]
    assert parse_ask_request({"question": "q"})["panel"] is None
    assert parse_ask_request({"question": "q", "panel": []})["panel"] is None


def test_the_server_passes_the_panel_through_and_can_drop_the_bulk() -> None:
    from prime_radiant.trunk.api import HeadResult, ToolCallRecord
    from prime_radiant.trunk.server import run_ask

    seen: dict = {}

    def fake_ask(**kwargs):
        seen.update(kwargs)
        return HeadResult(
            head="query",
            text="synthesis",
            trace=[ToolCallRecord(turn=1, name="cards_active_at", lens="material")],
            sidecar={"panel": {"branches": []}},
        )

    status, body = run_ask(
        {"question": "q", "panel": "material,institutional", "include_trace": False},
        fake_ask,
    )
    assert status == 200
    assert seen["panel"] == ["material", "institutional"]
    assert "trace" not in body
    assert body["sidecar"]["panel"] == {"branches": []}


def test_health_advertises_the_lens_roster_so_a_ui_need_not_hardcode_it() -> None:
    from prime_radiant.trunk.panel import panel_lens_catalogue

    catalogue = panel_lens_catalogue()
    assert [entry["key"] for entry in catalogue] == list(LENSES)
    assert all(entry["prior"] and entry["lineage"] for entry in catalogue)
