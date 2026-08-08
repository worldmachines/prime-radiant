"""Walker behaviour: determinism, each grammar's hops, graceful degradation.

Plan §16.2.2. Determinism is trunk invariant §2.1 and is the reason the walker
may sit in front of a head at all — a path-conditioned answer is only citable
if the path is reproducible.
"""

from __future__ import annotations

import duckdb
import pytest

from prime_radiant.ontology.grammars import (
    GRAMMARS,
    Filter,
    Grammar,
    Hop,
    RankKey,
    get_grammar,
    validate_grammar,
)
from prime_radiant.ontology.walker import BoundPath, walk
from tests.test_ontology_fixture import (  # noqa: F401 — fixtures
    BOE,
    CENTRAL_BANK,
    CHURCH,
    FED,
    JSC,
    LINEAGE,
    STATEVAR,
    VENICE,
    build_ontology_db,
    ontology_db,
    ontology_db_no_embeddings,
    ontology_db_no_ledger,
    ontology_db_twin,
)

_SYMBOLIC = ("causal_chain", "tension_dialectic", "era_succession")


def _fingerprint(paths) -> list:
    """Everything that must be stable run to run: order, bindings, keys."""
    return [(p.grammar, p.grammar_version, p.signature) for p in paths]


# --------------------------------------------------------------------------- #
# Determinism (trunk invariant §2.1)                                           #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("name", sorted(GRAMMARS))
def test_walking_twice_gives_identical_paths(name: str, ontology_db) -> None:
    first = walk(GRAMMARS[name], ontology_db)
    second = walk(GRAMMARS[name], ontology_db)
    assert _fingerprint(first.paths) == _fingerprint(second.paths)
    assert first.stats == second.stats
    assert first.notes == second.notes


@pytest.mark.parametrize("name", sorted(GRAMMARS))
def test_two_independently_built_dbs_agree(name: str, ontology_db, ontology_db_twin) -> None:
    # A separate connection, seeded from scratch — rules out any dependence on
    # insertion order or on state left behind by a previous walk.
    assert _fingerprint(walk(GRAMMARS[name], ontology_db).paths) == _fingerprint(
        walk(GRAMMARS[name], ontology_db_twin).paths
    )


def test_path_order_is_stable_under_row_reinsertion(ontology_db) -> None:
    """Physical row order must not leak into the result.

    Re-inserting the ledger rows in reverse gives DuckDB a different natural
    scan order; the walk must be unmoved.
    """
    grammar = get_grammar("causal_chain")
    before = _fingerprint(walk(grammar, ontology_db).paths)

    rows = ontology_db.execute("SELECT * FROM tensions ORDER BY id DESC").fetchall()
    columns = [d[0] for d in ontology_db.description]
    ontology_db.execute("DELETE FROM tensions")
    placeholders = ", ".join("?" for _ in columns)
    quoted = ", ".join(f'"{c}"' for c in columns)
    for row in rows:
        ontology_db.execute(
            f"INSERT INTO tensions ({quoted}) VALUES ({placeholders})", list(row)
        )

    assert _fingerprint(walk(grammar, ontology_db).paths) == before


# --------------------------------------------------------------------------- #
# Each shipped grammar binds what its description promises                     #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("name", sorted(GRAMMARS))
def test_every_grammar_binds_at_least_one_path(name: str, ontology_db) -> None:
    result = walk(GRAMMARS[name], ontology_db)
    assert not result.degraded, result.notes
    assert len(result) >= 1, f"{name} bound nothing on the fixture"


@pytest.mark.parametrize("name", sorted(GRAMMARS))
def test_bindings_come_out_in_hop_order(name: str, ontology_db) -> None:
    grammar = GRAMMARS[name]
    order = []
    for hop in grammar.hops:
        order.append(hop.binds)
        if hop.binds_edge:
            order.append(hop.binds_edge)
    for path in walk(grammar, ontology_db).paths:
        bound = [b.binding for b in path.bindings]
        assert bound == [n for n in order if n in set(bound)]


def test_causal_chain_ends_on_a_loading_tension(ontology_db) -> None:
    result = walk(get_grammar("causal_chain"), ontology_db)
    for path in result.paths:
        names = path.by_name
        assert names["tension"].get("phase") == "loading"
        # The tension must actually name the downstream machine it hangs off.
        assert names["downstream_machine"].key in names["tension"].get("machines")
        # And the coupling must be a coupling, not some other edge.
        assert names["coupling"].get("predicate") in (":coupledTo", ":crossEraCoupledTo")


def test_causal_chain_prefers_integrable_prime_movers(ontology_db) -> None:
    # §15.1: only an integrable quantity can arm a window, so the ranking rule
    # puts integrable movers first. The fixture has one of each.
    result = walk(get_grammar("causal_chain"), ontology_db)
    integrable = [p.by_name["prime_mover"].get("integrable") for p in result.paths]
    assert integrable[0] is True
    assert integrable == sorted(integrable, key=lambda v: not v)


def test_causal_chain_optional_readout_may_be_absent(ontology_db) -> None:
    """``tn:jsc:0002`` has no rupture signal; its paths must survive anyway."""
    result = walk(get_grammar("causal_chain"), ontology_db)
    by_tension = {
        p.by_name["tension"].key: p.by_name.get("rupture_signal") for p in result.paths
    }
    assert by_tension["tn:jsc:0002"] is None
    assert by_tension["tn:venice:0001"] is not None
    assert "The Doge is deposed" in str(by_tension["tn:venice:0001"].key)


def test_tension_dialectic_pairs_a_tension_with_a_distinct_counterparty(
    ontology_db,
) -> None:
    result = walk(get_grammar("tension_dialectic"), ontology_db)
    assert len(result) >= 1
    for path in result.paths:
        names = path.by_name
        assert names["source_machine"].key != names["counterparty"].key
        assert names["tension"].key != names["counter_tension"].key
        assert names["tension"].get("phase") in ("loading", "rupturing")


def test_tension_dialectic_never_seeds_a_latent_tension(ontology_db) -> None:
    result = walk(get_grammar("tension_dialectic"), ontology_db)
    assert all(p.by_name["tension"].key != "tn:fed:0004" for p in result.paths)


def test_tension_dialectic_finds_the_shared_era_landmark(ontology_db) -> None:
    # venice and the church both sit in MM/day, reached two legs out
    # (card -:hasSnapshot-> snapshot -:inLandmark-> landmark).
    result = walk(get_grammar("tension_dialectic"), ontology_db)
    shared = {
        p.by_name["shared_era_phase"].key
        for p in result.paths
        if "shared_era_phase" in p.by_name
    }
    assert ":landmark-MM-day" in shared


def test_era_succession_walks_lineage_to_a_category_candidate(ontology_db) -> None:
    result = walk(get_grammar("era_succession"), ontology_db)
    with_candidates = [p for p in result.paths if "category_candidate" in p.by_name]
    assert with_candidates
    path = with_candidates[0].by_name
    assert path["lineage"].key == LINEAGE
    assert path["successor_era"].key.startswith(":era-")
    # The candidate is a *different* card in the same lineage.
    assert path["category_candidate"].key not in (path["machine"].key, path["successor"].key)
    assert {p.by_name["category_candidate"].key for p in with_candidates} <= {
        BOE,
        FED,
        CENTRAL_BANK,
    }


def test_era_succession_only_traverses_succession_predicates(ontology_db) -> None:
    result = walk(get_grammar("era_succession"), ontology_db)
    predicates = {p.by_name["succession"].get("predicate") for p in result.paths}
    assert predicates <= {":succeeds", ":succeededBy"}


def test_topography_requires_a_cross_era_analog_and_a_shared_variable(
    ontology_db,
) -> None:
    result = walk(get_grammar("topography"), ontology_db)
    assert len(result) >= 1
    cards = {
        row[0]: row[1]
        for row in ontology_db.execute("SELECT id, parent_machine FROM cards").fetchall()
    }
    for path in result.paths:
        seed = path.by_name["seed_machine"].key
        analog = path.by_name["analog"].key
        # The neural map proposes; the symbolic walk disposes.
        assert cards[seed] != cards[analog]
        assert path.by_name["shared_statevar"].key == STATEVAR
    assert {(p.by_name["seed_machine"].key, p.by_name["analog"].key) for p in result.paths} <= {
        (VENICE, JSC),
        (JSC, VENICE),
    }


# --------------------------------------------------------------------------- #
# Graceful degradation                                                         #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("name", ["causal_chain", "tension_dialectic"])
def test_missing_ledger_degrades_with_a_reason(name: str, ontology_db_no_ledger) -> None:
    result = walk(GRAMMARS[name], ontology_db_no_ledger)
    assert result.degraded is True
    assert result.paths == ()
    assert any("ledger" in note for note in result.notes)
    assert any("kedro run --pipeline=ledger" in note for note in result.notes)


def test_missing_embeddings_degrades_without_raising(ontology_db_no_embeddings) -> None:
    result = walk(get_grammar("topography"), ontology_db_no_embeddings)
    assert result.degraded is True
    assert result.paths == ()
    assert any("semantic_emb" in note for note in result.notes)
    assert any("CF_AI_TOKEN" in note for note in result.notes)


def test_symbolic_grammars_are_unaffected_by_missing_embeddings(
    ontology_db, ontology_db_no_embeddings
) -> None:
    for name in _SYMBOLIC:
        assert _fingerprint(walk(GRAMMARS[name], ontology_db).paths) == _fingerprint(
            walk(GRAMMARS[name], ontology_db_no_embeddings).paths
        )


def test_walking_an_empty_database_returns_nothing_and_raises_nothing() -> None:
    conn = duckdb.connect(":memory:")
    try:
        for name in sorted(GRAMMARS):
            result = walk(GRAMMARS[name], conn)
            assert result.paths == ()
    finally:
        conn.close()


def test_a_corpus_with_no_matching_rows_is_not_an_error(ontology_db) -> None:
    ontology_db.execute("DELETE FROM tensions")
    result = walk(get_grammar("causal_chain"), ontology_db)
    # The ledger table still exists, so this is not degradation — just no path.
    assert result.degraded is False
    assert result.paths == ()


# --------------------------------------------------------------------------- #
# Hop semantics                                                                #
# --------------------------------------------------------------------------- #


def _probe(*hops: Hop, **kwargs) -> Grammar:
    return validate_grammar(
        Grammar(
            id="probe",
            version="v1",
            description="probe",
            ranking_note="bound node ids",
            hops=hops,
            **kwargs,
        )
    )


def test_optional_hop_that_binds_nothing_keeps_the_path(ontology_db) -> None:
    grammar = _probe(
        Hop(kind="seed", binds="machine", table="cards", filters=(Filter("id", "eq", CHURCH),)),
        Hop(
            kind="edge",
            binds="nowhere",
            anchor="machine",
            predicates=(":noSuchPredicate",),
            required=False,
        ),
    )
    result = walk(grammar, ontology_db)
    assert len(result) == 1
    assert "nowhere" not in result.paths[0].by_name


def test_required_hop_that_binds_nothing_prunes_the_path(ontology_db) -> None:
    grammar = _probe(
        Hop(kind="seed", binds="machine", table="cards", filters=(Filter("id", "eq", CHURCH),)),
        Hop(kind="edge", binds="nowhere", anchor="machine", predicates=(":noSuchPredicate",)),
    )
    assert walk(grammar, ontology_db).paths == ()


def test_optionality_cascades_to_dependent_hops(ontology_db) -> None:
    """A hop anchored on an unbound binding is skipped, not an error."""
    grammar = _probe(
        Hop(kind="seed", binds="machine", table="cards", filters=(Filter("id", "eq", CHURCH),)),
        Hop(
            kind="edge",
            binds="nowhere",
            anchor="machine",
            predicates=(":noSuchPredicate",),
            required=False,
        ),
        Hop(kind="edge", binds="downstream", anchor="nowhere", predicates=(":coupledTo",)),
    )
    result = walk(grammar, ontology_db)
    assert len(result) == 1
    assert set(result.paths[0].by_name) == {"machine"}


def test_distinct_from_blocks_a_self_loop(ontology_db) -> None:
    both = _probe(
        Hop(kind="seed", binds="a", table="cards", filters=(Filter("id", "eq", VENICE),)),
        Hop(kind="edge", binds="b", anchor="a", predicates=(":coupledTo",), direction="both"),
        Hop(kind="edge", binds="c", anchor="b", predicates=(":coupledTo",), direction="both"),
    )
    guarded = _probe(
        Hop(kind="seed", binds="a", table="cards", filters=(Filter("id", "eq", VENICE),)),
        Hop(kind="edge", binds="b", anchor="a", predicates=(":coupledTo",), direction="both"),
        Hop(
            kind="edge",
            binds="c",
            anchor="b",
            predicates=(":coupledTo",),
            direction="both",
            distinct_from=("a",),
        ),
    )
    unguarded_targets = {p.by_name["c"].key for p in walk(both, ontology_db).paths}
    guarded_targets = {p.by_name["c"].key for p in walk(guarded, ontology_db).paths}
    assert VENICE in unguarded_targets
    assert VENICE not in guarded_targets


def test_max_branch_caps_fan_out_after_ordering(ontology_db) -> None:
    def targets(cap: int) -> list[str]:
        grammar = _probe(
            Hop(kind="seed", binds="a", table="cards", filters=(Filter("id", "eq", VENICE),)),
            Hop(
                kind="edge",
                binds="b",
                anchor="a",
                predicates=(":coupledTo",),
                direction="out",
                order_by=("edge.weight:desc",),
                max_branch=cap,
            ),
        )
        return [p.by_name["b"].key for p in walk(grammar, ontology_db).paths]

    wide = targets(5)
    narrow = targets(1)
    assert len(narrow) == 1
    assert set(narrow) < set(wide)
    # The cap keeps the *top of the hop's order*, not an arbitrary row:
    # venice→jsc has weight 0.7, venice→church 0.5. (Note this is the hop's
    # order_by, not the final path rank — with no rank_by, paths come back
    # sorted by node id, which would have put the church first.)
    assert narrow == [JSC]


def test_filter_mode_any_is_a_disjunction(ontology_db) -> None:
    either = _probe(
        Hop(
            kind="seed",
            binds="a",
            table="cards",
            filters=(Filter("succeeds", "not_null"), Filter("succeeded_by", "not_null")),
            filter_mode="any",
        )
    )
    both = _probe(
        Hop(
            kind="seed",
            binds="a",
            table="cards",
            filters=(Filter("succeeds", "not_null"), Filter("succeeded_by", "not_null")),
            filter_mode="all",
        )
    )
    assert {p.by_name["a"].key for p in walk(either, ontology_db).paths} == {FED, CENTRAL_BANK}
    assert walk(both, ontology_db).paths == ()


def test_comparison_filters_work_on_numbers(ontology_db) -> None:
    # ``currency_index`` is a single-precision FLOAT, so 0.9 round-trips as
    # 0.89999997… — the threshold is chosen to sit clear of any stored value
    # rather than exactly on one.
    grammar = _probe(
        Hop(
            kind="seed",
            binds="a",
            table="cards",
            filters=(Filter("currency_index", "gt", 0.86),),
            max_branch=10,
        )
    )
    assert {p.by_name["a"].key for p in walk(grammar, ontology_db).paths} == {
        CHURCH,
        CENTRAL_BANK,
    }


def test_temporal_monotone_drops_edges_that_start_too_early(ontology_db) -> None:
    def run(monotone: bool) -> set[str]:
        grammar = _probe(
            Hop(
                kind="seed",
                binds="a",
                table="cards",
                filters=(Filter("id", "eq", JSC),),  # t_active_start = 1602
            ),
            Hop(
                kind="edge",
                binds="b",
                anchor="a",
                predicates=(":coupledTo", ":crossEraCoupledTo"),
                direction="both",
                temporal_monotone=monotone,
                max_branch=10,
            ),
        )
        return {
            (p.by_name["b"].key, p.by_name["b"].row.get("t_from"))
            for p in walk(grammar, ontology_db).paths
        }

    unrestricted = run(False)
    restricted = run(True)
    assert restricted < unrestricted
    assert all(t is None or t >= 1602 for _, t in restricted)
    assert any(t is not None and t < 1602 for _, t in unrestricted)


def test_max_paths_truncates_and_says_so(ontology_db) -> None:
    grammar = get_grammar("era_succession")
    full = walk(grammar, ontology_db)
    clipped = walk(grammar, ontology_db, max_paths=1)
    assert len(clipped) == 1
    assert clipped.paths[0].signature == full.paths[0].signature
    assert any("kept the top 1" in note for note in clipped.notes)


def test_expansion_budget_is_reported_not_raised(ontology_db) -> None:
    grammar = _probe(
        Hop(kind="seed", binds="a", table="cards", max_branch=10),
        Hop(kind="edge", binds="b", anchor="a", direction="both", max_branch=10),
        Hop(kind="edge", binds="c", anchor="b", direction="both", max_branch=10),
        max_expansions=5,
    )
    result = walk(grammar, ontology_db)
    assert any("expansion budget" in note for note in result.notes)


# --------------------------------------------------------------------------- #
# Result shape                                                                 #
# --------------------------------------------------------------------------- #


def test_bound_path_exposes_nodes_edges_and_a_readable_chain(ontology_db) -> None:
    path: BoundPath = walk(get_grammar("era_succession"), ontology_db).paths[0]
    assert path.node_ids
    assert path.edge_ids
    assert "→" in path.chain()
    payload = path.as_dict()
    assert payload["grammar"] == "era_succession"
    assert payload["grammar_version"] == "v1"
    assert [b["binding"] for b in payload["bindings"]][0] == "machine"


def test_walk_result_bound_nodes_are_deduped_in_rank_order(ontology_db) -> None:
    result = walk(get_grammar("causal_chain"), ontology_db)
    nodes = result.bound_nodes
    assert len(nodes) == len(set(nodes))
    assert nodes[0] == result.paths[0].node_ids[0]


def test_rank_by_puts_missing_values_last(ontology_db) -> None:
    """Dense-rank ordering: absent values sort last in *either* direction."""
    for direction in ("asc", "desc"):
        grammar = _probe(
            Hop(kind="seed", binds="a", table="cards", max_branch=10),
            rank_by=(RankKey("a", "t_active_end", direction),),
        )
        ends = [p.by_name["a"].get("t_active_end") for p in walk(grammar, ontology_db).paths]
        present = [e for e in ends if e is not None]
        assert ends[: len(present)] == present, direction
