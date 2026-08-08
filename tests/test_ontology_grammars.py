"""Grammar-spec validation (plan §16.2.1).

The load-bearing claim these tests defend is §16.4's: *grammars are data, not
code forks — adding a grammar must not touch walker or packer logic.* The last
test in this module proves it by inventing a grammar out of nothing and
walking it, with no production file edited.
"""

from __future__ import annotations

import dataclasses

import pytest

from prime_radiant.ontology.grammars import (
    CAUSAL_CHAIN,
    GRAMMARS,
    CrossFilter,
    Filter,
    Grammar,
    GrammarError,
    Hop,
    RankKey,
    get_grammar,
    split_field,
    split_order_key,
    validate_grammar,
)


def _grammar(*hops: Hop, **kwargs) -> Grammar:
    """A minimal valid grammar, so each test can break exactly one thing."""
    return Grammar(
        id=kwargs.pop("id", "probe"),
        version=kwargs.pop("version", "v1"),
        description=kwargs.pop("description", "probe grammar"),
        ranking_note=kwargs.pop("ranking_note", "by id"),
        hops=hops or (Hop(kind="seed", binds="a", table="cards"),),
        **kwargs,
    )


# --- the shipped menu ------------------------------------------------------- #


def test_the_four_planned_grammars_are_registered() -> None:
    assert set(GRAMMARS) == {
        "causal_chain",
        "tension_dialectic",
        "era_succession",
        "topography",
    }


@pytest.mark.parametrize("name", sorted(GRAMMARS))
def test_every_shipped_grammar_validates(name: str) -> None:
    assert validate_grammar(GRAMMARS[name]) is GRAMMARS[name]


@pytest.mark.parametrize("name", sorted(GRAMMARS))
def test_every_shipped_grammar_documents_its_ranking_rule(name: str) -> None:
    grammar = GRAMMARS[name]
    # §16.2.2 requires a documented, deterministic ranking rule per grammar.
    assert grammar.ranking_note.strip()
    assert grammar.rank_by
    assert grammar.description.strip()


@pytest.mark.parametrize("name", sorted(GRAMMARS))
def test_shipped_grammars_are_versioned_and_key_stably(name: str) -> None:
    grammar = GRAMMARS[name]
    assert grammar.version
    assert grammar.key == f"{grammar.id}@{grammar.version}"


def test_topography_is_the_only_grammar_needing_embeddings() -> None:
    needs = {n: g.requires for n, g in GRAMMARS.items()}
    assert "embeddings" in needs["topography"]
    assert all("embeddings" not in r for n, r in needs.items() if n != "topography")


def test_ledger_anchored_grammars_declare_the_ledger_capability() -> None:
    # §16.4: "grammars start from ledger rows". A grammar that reads a ledger
    # table must say so, or it cannot degrade gracefully when WS1 hasn't run.
    for name, grammar in GRAMMARS.items():
        tables = {h.table for h in grammar.hops}
        if tables & {"prime_movers", "tensions", "briefs"}:
            assert "ledger" in grammar.requires, name


def test_get_grammar_is_case_insensitive_and_lists_the_menu() -> None:
    assert get_grammar("CAUSAL_CHAIN") is CAUSAL_CHAIN
    with pytest.raises(ValueError, match="unknown path grammar"):
        get_grammar("no-such-grammar")


# --- structural validation -------------------------------------------------- #


def test_first_hop_must_be_a_seed() -> None:
    with pytest.raises(GrammarError, match="first hop must be a 'seed'"):
        validate_grammar(_grammar(Hop(kind="edge", binds="a", anchor="x")))


def test_duplicate_binding_names_are_rejected() -> None:
    with pytest.raises(GrammarError, match="duplicate binding name"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(kind="seed", binds="a", table="cards"),
            )
        )


def test_anchor_must_be_bound_by_an_earlier_hop() -> None:
    with pytest.raises(GrammarError, match="not bound by an earlier hop"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(kind="edge", binds="b", anchor="later"),
            )
        )


def test_a_hop_cannot_anchor_on_itself() -> None:
    # Straight-line only: self-reference would make the grammar cyclic.
    with pytest.raises(GrammarError, match="not bound by an earlier hop"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(kind="edge", binds="b", anchor="b"),
            )
        )


def test_unknown_hop_kind_is_rejected() -> None:
    with pytest.raises(GrammarError, match="unknown hop kind"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(kind="teleport", binds="b", anchor="a"),
            )
        )


def test_each_hop_kind_requires_its_own_fields() -> None:
    with pytest.raises(GrammarError, match="requires 'column'"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(kind="expand_list", binds="b", anchor="a"),
            )
        )
    with pytest.raises(GrammarError, match="requires 'anchor2'"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(kind="shared_target", binds="b", anchor="a"),
            )
        )


def test_seed_hops_take_no_anchor() -> None:
    with pytest.raises(GrammarError, match="takes no anchor"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(kind="seed", binds="b", table="cards", anchor="a"),
            )
        )


def test_only_edge_hops_may_bind_an_edge() -> None:
    with pytest.raises(GrammarError, match="only 'edge' hops can bind an edge"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(
                    kind="expand_list",
                    binds="b",
                    anchor="a",
                    column="machine_ids",
                    binds_edge="e",
                ),
            )
        )


def test_rank_keys_and_node_bindings_must_name_real_bindings() -> None:
    with pytest.raises(GrammarError, match="rank_by names unbound"):
        validate_grammar(_grammar(rank_by=(RankKey("ghost", "id"),)))
    with pytest.raises(GrammarError, match="node_bindings names unbound"):
        validate_grammar(_grammar(node_bindings=("ghost",)))


def test_ranking_note_is_mandatory() -> None:
    with pytest.raises(GrammarError, match="ranking_note is required"):
        validate_grammar(_grammar(ranking_note=""))


def test_unknown_capability_is_rejected() -> None:
    with pytest.raises(GrammarError, match="unknown capability"):
        validate_grammar(_grammar(requires=("telepathy",)))


def test_unknown_embedding_channel_is_rejected() -> None:
    with pytest.raises(GrammarError, match="unknown embedding channel"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(kind="embed_neighbors", binds="b", anchor="a", channel="vibes"),
            )
        )


@pytest.mark.parametrize("bad", ["sideways", "OUT", ""])
def test_bad_edge_direction_is_rejected(bad: str) -> None:
    with pytest.raises(GrammarError, match="bad direction"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(kind="edge", binds="b", anchor="a", direction=bad),
            )
        )


def test_unknown_filter_op_is_rejected() -> None:
    with pytest.raises(GrammarError, match="unknown filter op"):
        validate_grammar(
            _grammar(Hop(kind="seed", binds="a", table="cards", filters=(Filter("id", "sorta"),)))
        )


def test_set_ops_require_a_sequence_value() -> None:
    with pytest.raises(GrammarError, match="needs a sequence value"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards", filters=(Filter("id", "in", "x"),))
            )
        )


def test_cross_filters_must_reference_a_bound_binding() -> None:
    with pytest.raises(GrammarError, match="cross filter references unbound"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(
                    kind="edge",
                    binds="b",
                    anchor="a",
                    cross=(CrossFilter("card.parent_machine", "ne", "ghost", "parent_machine"),),
                ),
            )
        )


# --- the identifier allowlist is the injection boundary --------------------- #


def test_tables_come_from_an_allowlist() -> None:
    with pytest.raises(GrammarError, match="is not one of"):
        validate_grammar(_grammar(Hop(kind="seed", binds="a", table="pg_shadow")))


@pytest.mark.parametrize(
    "hostile",
    [
        "id; DROP TABLE cards",
        "id, (SELECT 1)",
        "1id",
        "id'",
        "",
    ],
)
def test_non_identifier_columns_are_refused(hostile: str) -> None:
    # Columns reach SQL by interpolation, so validation is the only barrier.
    with pytest.raises(GrammarError):
        validate_grammar(
            _grammar(Hop(kind="seed", binds="a", table="cards", filters=(Filter(hostile),)))
        )


def test_edge_hop_fields_must_be_row_qualified() -> None:
    with pytest.raises(GrammarError, match="must be qualified"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(kind="edge", binds="b", anchor="a", filters=(Filter("weight", "gt", 1),)),
            )
        )
    with pytest.raises(GrammarError, match="unknown row prefix"):
        validate_grammar(
            _grammar(
                Hop(kind="seed", binds="a", table="cards"),
                Hop(kind="edge", binds="b", anchor="a", filters=(Filter("evil.weight"),)),
            )
        )


def test_seed_hop_fields_must_not_be_qualified() -> None:
    with pytest.raises(GrammarError, match="must be an unqualified column"):
        validate_grammar(
            _grammar(Hop(kind="seed", binds="a", table="cards", filters=(Filter("card.id"),)))
        )


def test_bad_order_direction_is_rejected() -> None:
    with pytest.raises(GrammarError, match="bad order direction"):
        validate_grammar(
            _grammar(Hop(kind="seed", binds="a", table="cards", order_by=("id:sideways",)))
        )


def test_max_branch_must_be_positive() -> None:
    with pytest.raises(GrammarError, match="max_branch must be"):
        validate_grammar(_grammar(Hop(kind="seed", binds="a", table="cards", max_branch=0)))


# --- parsing helpers -------------------------------------------------------- #


@pytest.mark.parametrize(
    "entry,expected",
    [
        ("weight:desc", ("weight", "desc")),
        ("id", ("id", "asc")),
        ("edge.weight:desc", ("edge.weight", "desc")),
    ],
)
def test_split_order_key(entry: str, expected: tuple[str, str]) -> None:
    assert split_order_key(entry) == expected


@pytest.mark.parametrize(
    "entry,expected",
    [("card.parent_machine", ("card", "parent_machine")), ("id", (None, "id"))],
)
def test_split_field(entry: str, expected: tuple[str | None, str]) -> None:
    assert split_field(entry) == expected


# --- grammars are data ------------------------------------------------------ #


def test_grammars_are_immutable_data() -> None:
    # Frozen dataclasses: a grammar cannot be mutated into a different one at
    # runtime, so `key` really identifies the spec that produced a path.
    with pytest.raises(dataclasses.FrozenInstanceError):
        CAUSAL_CHAIN.id = "other"  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        CAUSAL_CHAIN.hops[0].max_branch = 99  # type: ignore[misc]


def test_a_brand_new_grammar_needs_no_walker_or_packer_change(ontology_db) -> None:
    """§16.4's contract, exercised end to end.

    This grammar exists only inside this test — no production file mentions
    it — yet it walks and packs. That is the whole point of hops-as-data.
    """
    from prime_radiant.ontology.packer import PathContextAssembler
    from prime_radiant.ontology.walker import walk

    invented = validate_grammar(
        Grammar(
            id="invented_here",
            version="v0",
            description="Cards that hold a motor, and the motor they hold.",
            ranking_note="Currency index descending; ties on bound node ids.",
            hops=(
                Hop(
                    kind="seed",
                    binds="machine",
                    table="cards",
                    order_by=("currency_index:desc", "id:asc"),
                    max_branch=3,
                ),
                Hop(
                    kind="edge",
                    binds="motor",
                    anchor="machine",
                    predicates=(":hasMotor",),
                    direction="out",
                    order_by=("node.uri:asc",),
                ),
            ),
            rank_by=(RankKey("machine", "currency_index", "desc"),),
            node_bindings=("machine", "motor"),
        )
    )

    result = walk(invented, ontology_db)
    assert len(result) >= 2
    assert all(p.grammar == "invented_here" for p in result.paths)
    assert all(str(p.by_name["motor"].key).startswith(":motor-") for p in result.paths)

    bundle = PathContextAssembler(invented, char_budget=4_000).assemble(
        "which motors?", None, ontology_db
    )
    assert bundle.sidecar["ontological_path"]["grammar"] == "invented_here@v0"
    assert bundle.char_count <= 4_000


# Fixtures live in test_ontology_fixture; importing binds them for pytest.
from tests.test_ontology_fixture import ontology_db  # noqa: E402,F401
