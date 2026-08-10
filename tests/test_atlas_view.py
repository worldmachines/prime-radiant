"""``sidecar.atlas_view`` — plan §18.2 deep links, pure-function contract.

The Atlas's URL schema (``site/atlas/app.js``) is ``y`` / ``sel`` /
``grammar`` + ``nodes``. These tests pin the construction rules and the
end-to-end guarantee that *every* head result carries the field.
"""

from __future__ import annotations

from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

from prime_radiant.reasoning.adapter import FakeAdapter, final_turn, tool_turn
from prime_radiant.trunk.api import ask
from prime_radiant.trunk.atlas_view import MAX_NODES, build_atlas_view
from prime_radiant.trunk.context import ContextBundle, ContextSection

_VENICE = "machine:venice-1500-maritime-trade"
_CHURCH = "machine:catholic-church"


def _params(url: str) -> dict[str, str]:
    return {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}


# --- the pure function ------------------------------------------------------ #


def test_year_prefers_pivot_over_ref() -> None:
    url = build_atlas_view(cited_card_ids=[_VENICE], pivot_year=1650, ref_year=2026)
    assert _params(url)["y"] == "1650"


def test_ref_year_is_the_fallback() -> None:
    url = build_atlas_view(cited_card_ids=[_VENICE], ref_year=2026)
    assert _params(url)["y"] == "2026"


def test_without_an_ontological_path_nodes_are_the_cited_ids() -> None:
    url = build_atlas_view(cited_card_ids=[_VENICE, _CHURCH], ref_year=2026)
    params = _params(url)

    assert url.startswith("/atlas/?")
    assert params["nodes"] == f"{_VENICE},{_CHURCH}"
    assert params["sel"] == _VENICE
    # No grammar without a bound path — the Atlas would ignore it anyway.
    assert "grammar" not in params


def test_an_ontological_path_supplies_grammar_and_bound_nodes() -> None:
    sidecar = {
        "ontological_path": {
            "grammar": "causal_chain@v1",
            "bound_nodes": ["machine:a", "machine:b", "machine:c"],
        }
    }
    params = _params(
        build_atlas_view(sidecar=sidecar, cited_card_ids=[_VENICE], pivot_year=1700)
    )

    assert params["grammar"] == "causal_chain@v1"
    # The walked path beats the citation list as the constellation payload.
    assert params["nodes"] == "machine:a,machine:b,machine:c"
    # …but selection still follows what was actually cited.
    assert params["sel"] == _VENICE


def test_bound_nodes_select_themselves_when_nothing_was_cited() -> None:
    sidecar = {"ontological_path": {"grammar": "topography", "bound_nodes": ["machine:a"]}}
    params = _params(build_atlas_view(sidecar=sidecar, cited_card_ids=[], ref_year=2026))

    assert params["sel"] == "machine:a"
    assert params["grammar"] == "topography"


def test_grammar_without_bound_nodes_is_dropped() -> None:
    sidecar = {"ontological_path": {"grammar": "era_succession", "bound_nodes": []}}
    params = _params(
        build_atlas_view(sidecar=sidecar, cited_card_ids=[_VENICE], ref_year=2026)
    )

    assert "grammar" not in params
    assert params["nodes"] == _VENICE


def test_edge_ids_never_enter_nodes_or_sel() -> None:
    params = _params(
        build_atlas_view(
            cited_card_ids=["coupling:a-b", _VENICE, "cross_era:x"], ref_year=2026
        )
    )
    assert params["nodes"] == _VENICE
    assert params["sel"] == _VENICE


def test_duplicate_ids_collapse_in_order() -> None:
    params = _params(
        build_atlas_view(cited_card_ids=[_CHURCH, _VENICE, _CHURCH], ref_year=2026)
    )
    assert params["nodes"] == f"{_CHURCH},{_VENICE}"


def test_node_list_is_capped() -> None:
    ids = [f"machine:card-{i:03d}" for i in range(MAX_NODES + 15)]
    params = _params(build_atlas_view(cited_card_ids=ids, ref_year=2026))
    assert len(params["nodes"].split(",")) == MAX_NODES


def test_a_result_with_nothing_to_show_still_yields_a_year_view() -> None:
    params = _params(build_atlas_view(cited_card_ids=[], ref_year=2026))
    assert params == {"y": "2026"}


def test_no_year_and_no_nodes_degrades_to_the_bare_atlas() -> None:
    assert build_atlas_view() == "/atlas/"


def test_colons_and_commas_are_left_readable() -> None:
    """The Atlas splits on ',' and ids contain ':' — percent-encoding both
    would work but makes the link unreadable in the UI, so they stay literal."""
    url = build_atlas_view(cited_card_ids=[_VENICE, _CHURCH], ref_year=2026)
    assert "machine:venice-1500-maritime-trade,machine:catholic-church" in url
    assert "%3A" not in url and "%2C" not in url


def test_the_function_is_pure() -> None:
    sidecar = {"ontological_path": {"grammar": "g", "bound_nodes": ["machine:a"]}}
    before = repr(sidecar)
    build_atlas_view(sidecar=sidecar, cited_card_ids=[_VENICE], ref_year=2026)
    assert repr(sidecar) == before


# --- every head carries it -------------------------------------------------- #


@pytest.fixture
def sandbox(tmp_path, monkeypatch) -> Path:
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _script() -> FakeAdapter:
    return FakeAdapter(
        [
            tool_turn("cite_machine", {"id": _VENICE, "year": 1500}, call_id="c1"),
            final_turn(f"Venice traded. [cite_machine:{_VENICE}]"),
        ]
    )


def test_query_head_result_carries_an_atlas_view(sandbox, seeded_duckdb) -> None:
    result = ask("q", conn=seeded_duckdb, adapter=_script(), root=sandbox)
    params = _params(result.sidecar["atlas_view"])

    assert params["y"] == "2026"  # the corpus ref year
    assert params["sel"] == _VENICE


def test_pivot_year_moves_the_view(sandbox, seeded_duckdb) -> None:
    result = ask(
        "q", conn=seeded_duckdb, adapter=_script(), root=sandbox, pivot_year=1500
    )
    assert _params(result.sidecar["atlas_view"])["y"] == "1500"


def test_story_head_result_carries_an_atlas_view(sandbox, seeded_duckdb) -> None:
    adapter = FakeAdapter(
        [
            tool_turn("cards_active_at", {"year": 1500}, call_id="c1"),
            final_turn(f"The tide came in. [cite_machine:{_VENICE}]"),
        ]
    )
    result = ask(
        "Tell a story.",
        head="story",
        conn=seeded_duckdb,
        adapter=adapter,
        root=sandbox,
        pivot_year=1500,
    )
    params = _params(result.sidecar["atlas_view"])

    assert params["y"] == "1500"
    assert params["sel"] == _VENICE


def test_an_assembler_supplied_path_reaches_the_atlas_view(sandbox, seeded_duckdb) -> None:
    """WS7's packer writes ontological_path into the bundle sidecar; the view
    must pick it up without ask() knowing paths exist."""

    class PathPacker:
        name = "path-stub"

        def assemble(self, question, head, db, **kwargs) -> ContextBundle:
            return ContextBundle(
                sections=(ContextSection("slices", "SLICES", "kg:walk"),),
                sidecar={
                    "ontological_path": {
                        "grammar": "tension_dialectic@v1",
                        "bound_nodes": [_CHURCH, _VENICE],
                    }
                },
            )

    result = ask(
        "q",
        conn=seeded_duckdb,
        adapter=_script(),
        root=sandbox,
        context_assembler=PathPacker(),
    )
    params = _params(result.sidecar["atlas_view"])

    assert params["grammar"] == "tension_dialectic@v1"
    assert params["nodes"] == f"{_CHURCH},{_VENICE}"
    assert params["sel"] == _VENICE
