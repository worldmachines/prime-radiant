"""Packer behaviour: hard budget, slices not cards, complete provenance.

Plan §16.2.3. The three properties that make the packer worth having, each
asserted here rather than assumed:

1. the bundle **never** exceeds its character budget, at any budget;
2. a card contributes a *slice* — digest line plus bound facts — never its
   whole payload, which is the entire point of path-guided context;
3. every context item carries provenance naming the binding path that put it
   there, which is what §17.1's level-1 disclosure renders.
"""

from __future__ import annotations

import json

import pytest

from prime_radiant.ontology.grammars import GRAMMARS, get_grammar
from prime_radiant.ontology.packer import (
    DEFAULT_ALLOCATION,
    DEFAULT_CHAR_BUDGET,
    PathContextAssembler,
)
from prime_radiant.ontology.walker import walk
from prime_radiant.trunk.context import ContextAssembler, ContextBundle
from tests.test_ontology_fixture import (  # noqa: F401 — fixtures
    CHURCH,
    JSC,
    VENICE,
    ontology_db,
    ontology_db_no_embeddings,
    ontology_db_no_ledger,
)

_SYMBOLIC = ("causal_chain", "tension_dialectic", "era_succession")


def _assemble(grammar: str, db, **kwargs) -> ContextBundle:
    return PathContextAssembler(grammar, **kwargs).assemble("what is loading?", None, db)


# --------------------------------------------------------------------------- #
# The seam                                                                     #
# --------------------------------------------------------------------------- #


def test_it_satisfies_the_context_assembler_protocol() -> None:
    assembler = PathContextAssembler("causal_chain")
    assert isinstance(assembler, ContextAssembler)
    assert assembler.name == "path:causal_chain"


def test_it_accepts_a_grammar_id_or_a_grammar_object() -> None:
    by_id = PathContextAssembler("causal_chain")
    by_object = PathContextAssembler(GRAMMARS["causal_chain"])
    assert by_id.grammar is by_object.grammar
    with pytest.raises(ValueError, match="unknown path grammar"):
        PathContextAssembler("nope")


def test_allocation_is_normalised_to_one() -> None:
    assembler = PathContextAssembler("causal_chain", allocation={"paths": 2, "cards": 2})
    assert sum(assembler.allocation.values()) == pytest.approx(1.0)
    assert sum(DEFAULT_ALLOCATION.values()) == pytest.approx(1.0)


# --------------------------------------------------------------------------- #
# The hard budget                                                              #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("name", sorted(GRAMMARS))
@pytest.mark.parametrize("budget", [200, 900, 3_000, 12_000, DEFAULT_CHAR_BUDGET])
def test_budget_is_never_exceeded(name: str, budget: int, ontology_db) -> None:
    bundle = _assemble(name, ontology_db, char_budget=budget)
    assert bundle.char_count <= budget


def test_a_budget_too_small_for_anything_still_returns_a_bundle(ontology_db) -> None:
    bundle = _assemble("causal_chain", ontology_db, char_budget=40)
    assert bundle.char_count <= 40
    # The run context survives, truncated, rather than the bundle going empty.
    assert bundle.sections
    assert bundle.sidecar["ontological_path"]["grammar"] == "causal_chain@v1"


def test_a_tighter_budget_packs_strictly_less(ontology_db) -> None:
    generous = _assemble("causal_chain", ontology_db, char_budget=20_000)
    tight = _assemble("causal_chain", ontology_db, char_budget=2_500)
    assert tight.char_count < generous.char_count
    assert len(tight.sections) < len(generous.sections)
    assert tight.stats["items_omitted"] > generous.stats["items_omitted"]


def test_omissions_are_counted_by_category(ontology_db) -> None:
    bundle = _assemble("causal_chain", ontology_db, char_budget=1_200)
    assert bundle.stats["items_omitted"] >= 1
    assert sum(bundle.stats["omitted_by_category"].values()) == bundle.stats["items_omitted"]


def test_the_path_narrative_is_never_dropped_whole(ontology_db) -> None:
    """It is what makes the rest of the bundle interpretable."""
    for budget in (1_500, 4_000, 12_000):
        bundle = _assemble("era_succession", ontology_db, char_budget=budget)
        names = [s.name for s in bundle.sections]
        assert "ontological_path" in names, budget
        # It shrinks by rendering fewer chains rather than by disappearing.
        section = next(s for s in bundle.sections if s.name == "ontological_path")
        assert "ONTOLOGICAL PATH" in section.content


def test_the_path_section_shrinks_to_fit_its_allowance(ontology_db) -> None:
    small = _assemble("era_succession", ontology_db, char_budget=1_500)
    large = _assemble("era_succession", ontology_db, char_budget=20_000)
    chains_small = _chain_lines(small)
    chains_large = _chain_lines(large)
    assert len(chains_small) < len(chains_large)
    assert "further bound path(s) not shown" in _section(small, "ontological_path")


def _section(bundle: ContextBundle, name: str) -> str:
    return next(s.content for s in bundle.sections if s.name == name)


def _chain_lines(bundle: ContextBundle) -> list[str]:
    return [
        line
        for line in _section(bundle, "ontological_path").splitlines()
        if "→" in line
    ]


# --------------------------------------------------------------------------- #
# Slices, not whole cards                                                      #
# --------------------------------------------------------------------------- #


def test_card_sections_are_slices_not_payloads(ontology_db) -> None:
    bundle = _assemble("causal_chain", ontology_db, char_budget=20_000)
    card_sections = [s for s in bundle.sections if s.name.startswith("card:")]
    assert card_sections

    payloads = {
        row[0]: row[1]
        for row in ontology_db.execute("SELECT id, payload FROM cards").fetchall()
    }
    for section in card_sections:
        card_id = section.name.removeprefix("card:")
        # The raw payload JSON never appears verbatim in the window.
        assert payloads[card_id] not in section.content
        assert "state_variables" not in section.content
        # A slice is a header plus bound facts, not a document.
        assert section.char_count < len(payloads[card_id]) or section.char_count < 900


def test_a_card_slice_leads_with_its_digest_line(ontology_db) -> None:
    bundle = _assemble("tension_dialectic", ontology_db, char_budget=20_000)
    section = _section(bundle, f"card:{VENICE}")
    header = section.splitlines()[0]
    assert header.startswith(VENICE)
    assert "MM/dusk" in header
    assert "1100–1797" in header  # the active window, not the whole timeline


def test_slices_carry_the_facts_the_path_actually_bound(ontology_db) -> None:
    bundle = _assemble("causal_chain", ontology_db, char_budget=20_000)
    venice = _section(bundle, f"card:{VENICE}")
    # The coupling record that was traversed…
    assert ":coupledTo" in venice
    assert "strength=" in venice
    # …and the prime mover the path started from.
    assert "prime mover trade_volume compounds here" in venice
    assert "integrable=yes" in venice


def test_tension_items_land_on_the_machines_they_name(ontology_db) -> None:
    bundle = _assemble("tension_dialectic", ontology_db, char_budget=20_000)
    church = _section(bundle, f"card:{CHURCH}")
    assert "tension [" in church
    assert "legitimacy_debt" in church or "zombie_load_bearing" in church
    assert "rupture signal:" in church


def test_ledger_rows_get_their_own_sections(ontology_db) -> None:
    bundle = _assemble("causal_chain", ontology_db, char_budget=20_000)
    ledger = [s for s in bundle.sections if s.name.startswith("ledger:")]
    assert ledger
    content = "\n".join(s.content for s in ledger)
    assert "PRIME MOVER" in content
    assert "integrable: yes" in content


def test_only_cards_the_walk_bound_are_packed(ontology_db) -> None:
    bundle = _assemble("topography", ontology_db, char_budget=20_000)
    packed = {s.name.removeprefix("card:") for s in bundle.sections if s.name.startswith("card:")}
    bound = set(walk(get_grammar("topography"), ontology_db).bound_nodes)
    assert packed <= bound
    # 6 cards exist; the path binds two of them. That gap is the whole point.
    assert len(packed) < ontology_db.execute("SELECT count(*) FROM cards").fetchone()[0]


# --------------------------------------------------------------------------- #
# Provenance                                                                   #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("name", _SYMBOLIC)
def test_every_item_has_its_own_provenance_entry(name: str, ontology_db) -> None:
    bundle = _assemble(name, ontology_db, char_budget=20_000)
    assert len(bundle.provenance) == len(bundle.sections)
    assert all(source for source in bundle.provenance.values())


@pytest.mark.parametrize("name", _SYMBOLIC)
def test_provenance_names_the_grammar_and_the_binding_path(name: str, ontology_db) -> None:
    grammar = GRAMMARS[name]
    bundle = _assemble(name, ontology_db, char_budget=20_000)
    for section_name, source in bundle.provenance.items():
        if section_name == "run_context":
            continue
        assert source.startswith(f"ontology:{grammar.key}")
        if section_name.startswith(("card:", "ledger:")):
            assert "path=" in source
            assert "chain=" in source
            # The chain names real bindings, in hop order.
            chain = source.split("chain=")[1].split("|")[0].split("→")
            assert set(chain) <= set(grammar.binding_names)
            positions = [grammar.binding_names.index(b) for b in chain]
            assert positions == sorted(positions)


def test_bundle_records_the_corpus_manifest_hash(ontology_db) -> None:
    bundle = _assemble("causal_chain", ontology_db, char_budget=20_000)
    assert bundle.corpus_manifest_hash
    assert len(bundle.corpus_manifest_hash) == 64  # sha256 hex


# --------------------------------------------------------------------------- #
# Sidecar (§16.2.4)                                                            #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("name", sorted(GRAMMARS))
def test_sidecar_carries_grammar_and_bound_nodes(name: str, ontology_db) -> None:
    bundle = _assemble(name, ontology_db, char_budget=20_000)
    entry = bundle.sidecar["ontological_path"]
    grammar = GRAMMARS[name]
    assert entry["grammar"] == grammar.key
    assert entry["grammar_id"] == grammar.id
    assert entry["grammar_version"] == grammar.version
    assert entry["bound_nodes"] == list(walk(grammar, ontology_db).bound_nodes)
    assert entry["ranking_note"] == grammar.ranking_note


def test_sidecar_is_json_serialisable(ontology_db) -> None:
    # It has to survive the trace JSONL and the §17 provenance UI.
    bundle = _assemble("causal_chain", ontology_db, char_budget=20_000)
    round_tripped = json.loads(json.dumps(bundle.sidecar, default=str))
    assert round_tripped["ontological_path"]["path_count"] >= 1


def test_sidecar_chains_match_the_rendered_paths(ontology_db) -> None:
    bundle = _assemble("era_succession", ontology_db, char_budget=20_000)
    entry = bundle.sidecar["ontological_path"]
    rendered = _chain_lines(bundle)
    for chain in entry["chains"][: len(rendered)]:
        assert any(chain in line for line in rendered)


# --------------------------------------------------------------------------- #
# Degradation and fallback                                                     #
# --------------------------------------------------------------------------- #


def test_degraded_grammar_falls_back_to_the_corpus_index(ontology_db_no_embeddings) -> None:
    bundle = _assemble("topography", ontology_db_no_embeddings, char_budget=8_000)
    assert bundle.stats["degraded"] is True
    assert bundle.stats["fell_back_to_digest"] is True
    assert bundle.char_count <= 8_000
    names = [s.name for s in bundle.sections]
    assert "corpus_index_fallback" in names
    # The fallback announces itself — a path-conditioned answer must never
    # silently become an unconditioned one.
    assert "bound no context" in _section(bundle, "corpus_index_fallback")
    assert bundle.sidecar["ontological_path"]["fell_back_to_digest"] is True
    assert bundle.sidecar["ontological_path"]["notes"]


def test_fallback_can_be_switched_off(ontology_db_no_embeddings) -> None:
    bundle = PathContextAssembler(
        "topography", char_budget=8_000, fallback_to_digest=False
    ).assemble("q", None, ontology_db_no_embeddings)
    assert [s.name for s in bundle.sections] == ["run_context"]
    assert bundle.stats["fell_back_to_digest"] is False


def test_missing_ledger_degrades_rather_than_raising(ontology_db_no_ledger) -> None:
    bundle = _assemble("causal_chain", ontology_db_no_ledger, char_budget=8_000)
    assert bundle.stats["degraded"] is True
    assert bundle.char_count <= 8_000
    assert any("ledger" in n for n in bundle.sidecar["ontological_path"]["notes"])


def test_run_context_flags_a_degraded_walk_to_the_model(ontology_db_no_embeddings) -> None:
    bundle = _assemble("topography", ontology_db_no_embeddings, char_budget=8_000)
    assert "could not run here" in _section(bundle, "run_context")


def test_run_context_states_the_grammar_and_path_count(ontology_db) -> None:
    bundle = _assemble("causal_chain", ontology_db, char_budget=20_000)
    run_context = _section(bundle, "run_context")
    assert "causal_chain@v1" in run_context
    assert "bound paths:" in run_context
    assert 'reference year ("now"): 2026' in run_context


def test_pivot_year_and_register_reach_the_run_context(ontology_db) -> None:
    bundle = PathContextAssembler("causal_chain", char_budget=20_000).assemble(
        "q", None, ontology_db, pivot_year=1900, register="seldon", hearer="the board"
    )
    run_context = _section(bundle, "run_context")
    assert "pivot year: 1900" in run_context
    assert "register: seldon" in run_context
    assert "hearer: the board" in run_context


def test_render_joins_every_section(ontology_db) -> None:
    bundle = _assemble("causal_chain", ontology_db, char_budget=20_000)
    rendered = bundle.render()
    for section in bundle.sections:
        assert section.content in rendered
