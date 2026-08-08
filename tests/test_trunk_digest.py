"""Unit tests for the corpus digest (``prime_radiant.trunk.digest``).

Fully offline — the digest node's contract is that it needs parsed cards and
nothing else (no Cloudflare, no embeddings, no DuckDB).
"""

from __future__ import annotations

import json

import pytest
import yaml

from prime_radiant.pipelines.embeddings.nodes import build_corpus_digest as digest_node
from prime_radiant.trunk import digest as D


_CARD = {
    "id": "machine:venice-1500-maritime-trade",
    "name": "Venice Maritime Trade",
    "description": "Mediterranean entrepot. A second sentence that should not appear.",
    "target": "Route Levantine goods into Europe via a state-run galley system",
    "parent_machine": "MM",
    "phase_in_parent": "dusk",
    "t_active_start": 1100,
    "t_active_end": 1797,
    "couplings": [
        {"target_id": "machine:catholic-church", "kind": "legitimation", "strength": 0.5},
        {"target_id": "machine:joint-stock-co-1602", "kind": "organizational", "strength": 0.7},
    ],
    "cross_era_couplings": [
        {"target_id": "machine:container-shipping", "kind": "substrate_provision", "strength": 0.9},
    ],
}

# The plan §5 format, as a YAML literal block would preserve it.
_TENSIONS_LITERAL = """Some prose about the machine.

## Tensions
- kind: zombie_load_bearing
  counterparty: machine:catholic-church
  claim: The galley system persists after its escort rationale has gone.
  rupture_signal: Convoy subsidies exceed cargo margin for three seasons.
  phase: loading
- kind: coupling_divergence
  counterparty: Ottoman customs regime
  claim: Trade routes and tax authority drift apart.
  rupture_signal: Levant tariff renegotiation fails.
  phase: latent
"""

# The same block after YAML `>-` folding collapses every newline into a space.
_TENSIONS_FOLDED = " ".join(_TENSIONS_LITERAL.split())


# --- field extraction ------------------------------------------------------- #


def test_card_digest_extracts_the_planned_fields() -> None:
    d = D.card_digest(_CARD)
    assert d is not None
    assert d.id == "machine:venice-1500-maritime-trade"
    assert d.era == "MM" and d.phase == "dusk"
    assert d.active_from == 1100 and d.active_to == 1797
    assert d.function.startswith("Route Levantine goods")
    assert d.window == "1100–1797"


def test_open_active_window_reads_as_present() -> None:
    d = D.card_digest({**_CARD, "t_active_end": None})
    assert d.window == "1100–present"


def test_card_digest_accepts_a_duckdb_row_with_payload() -> None:
    row = {
        "id": _CARD["id"],
        "name": _CARD["name"],
        "parent_machine": "MM",
        "phase_in_parent": "dusk",
        "t_active_start": 1100,
        "t_active_end": 1797,
        "currency_index": 0.25,
        "payload": json.dumps(_CARD),
    }
    d = D.card_digest(row)
    assert d.currency_index == pytest.approx(0.25)
    assert d.era == "MM" and d.window == "1100–1797"
    # Couplings live in the payload, not in the row's columns.
    assert [c.target_id for c in d.couplings] == [
        "machine:joint-stock-co-1602",
        "machine:catholic-church",
        "machine:container-shipping",
    ]


def test_card_without_id_is_skipped() -> None:
    assert D.card_digest({"name": "no id"}) is None


def test_one_line_function_prefers_target_then_first_sentence() -> None:
    assert D.one_line_function(_CARD).startswith("Route Levantine")
    without_target = {k: v for k, v in _CARD.items() if k != "target"}
    assert D.one_line_function(without_target) == "Mediterranean entrepot."


def test_one_line_function_ignores_the_tensions_block() -> None:
    card = {"id": "machine:x", "description": _TENSIONS_LITERAL}
    assert "kind:" not in (D.one_line_function(card) or "")


def test_couplings_are_ranked_and_capped() -> None:
    d = D.card_digest(_CARD, max_couplings=2)
    assert len(d.couplings) == 2
    # Intra-era first, strongest first; the cross-era one sorts last despite 0.9.
    assert [c.target_id for c in d.couplings] == [
        "machine:joint-stock-co-1602",
        "machine:catholic-church",
    ]


def test_cross_era_couplings_are_flagged() -> None:
    d = D.card_digest(_CARD, max_couplings=5)
    cross = [c for c in d.couplings if c.cross_era]
    assert [c.target_id for c in cross] == ["machine:container-shipping"]


# --- tensions parsing (decision B / plan §5) -------------------------------- #


def test_no_tensions_heading_yields_empty_list() -> None:
    assert D.parse_tensions(_CARD["description"]) == []
    assert D.parse_tensions(None) == []
    assert D.card_digest(_CARD).tensions == []


def test_tensions_parsed_from_a_literal_block() -> None:
    tensions = D.parse_tensions(_TENSIONS_LITERAL)
    assert len(tensions) == 2
    first = tensions[0]
    assert first.kind == "zombie_load_bearing"
    assert first.counterparty == "machine:catholic-church"
    assert first.phase == "loading"
    assert first.claim.startswith("The galley system persists")
    assert first.rupture_signal.startswith("Convoy subsidies")


def test_tensions_parsed_from_a_yaml_folded_block() -> None:
    """`description` is a `>-` scalar on most cards, so newlines are gone."""
    tensions = D.parse_tensions(_TENSIONS_FOLDED)
    assert len(tensions) == 2
    assert [t.kind for t in tensions] == ["zombie_load_bearing", "coupling_divergence"]
    assert tensions[1].counterparty == "Ottoman customs regime"


def test_tensions_survive_the_augment_script_splice() -> None:
    """WS-C → WS0 integration: the shape `scripts/augment_tensions.py` writes.

    That script appends the block as *extra-indented* lines inside the card's
    existing `>-` folded scalar. YAML then produces a hybrid — some line
    breaks folded to spaces, some preserved — which is precisely why the
    parser is lenient rather than line-oriented.
    """
    raw = (
        "id: machine:test\n"
        "description: >-\n"
        "  Venice ran a state galley system that outlived its escort rationale.\n"
        "  A second folded sentence.\n"
        "\n"
        "  ## Tensions\n"
        "  - kind: zombie_load_bearing\n"
        "    counterparty: machine:catholic-church\n"
        "    claim: The galley system persists after its escort rationale has gone.\n"
        "    rupture_signal: Convoy subsidies exceed cargo margin for three seasons.\n"
        "    phase: loading\n"
        "  - kind: coupling_divergence\n"
        "    counterparty: Ottoman customs regime\n"
        "    claim: Trade routes and tax authority drift apart.\n"
        "    rupture_signal: Levant tariff renegotiation fails.\n"
        "    phase: latent\n"
    )
    card = yaml.safe_load(raw)
    digest = D.card_digest(card)

    assert [t.kind for t in digest.tensions] == [
        "zombie_load_bearing",
        "coupling_divergence",
    ]
    assert digest.tensions[0].phase == "loading"
    assert digest.tensions[0].counterparty == "machine:catholic-church"
    assert digest.tensions[1].rupture_signal == "Levant tariff renegotiation fails."
    # The one-line function must not leak the tensions block.
    assert digest.function == "Venice ran a state galley system that outlived its escort rationale."


def test_tensions_tolerate_missing_fields() -> None:
    tensions = D.parse_tensions("## Tensions\n- kind: legitimacy_debt\n  claim: Only two fields.\n")
    assert len(tensions) == 1
    assert tensions[0].kind == "legitimacy_debt"
    assert tensions[0].phase is None


def test_tensions_block_ends_at_the_next_heading() -> None:
    text = _TENSIONS_LITERAL + "\n## Sources\n- kind: not_a_tension\n"
    assert len(D.parse_tensions(text)) == 2


# --- corpus-level operations ------------------------------------------------ #


def test_build_corpus_digest_sorts_by_id_and_drops_id_less_cards() -> None:
    digests = D.build_corpus_digest([{"id": "machine:b"}, {"name": "skip"}, {"id": "machine:a"}])
    assert [d.id for d in digests] == ["machine:a", "machine:b"]


def test_manifest_hash_is_stable_and_content_sensitive() -> None:
    a = D.build_corpus_digest([_CARD])
    b = D.build_corpus_digest([_CARD])
    changed = D.build_corpus_digest([{**_CARD, "target": "something else"}])
    assert D.corpus_manifest_hash(a) == D.corpus_manifest_hash(b)
    assert D.corpus_manifest_hash(a) != D.corpus_manifest_hash(changed)


def test_markdown_renders_cards_under_era_headings() -> None:
    md = D.render_markdown(D.build_corpus_digest([_CARD]))
    assert "# Prime Radiant — corpus digest" in md
    assert "## MM (1 cards)" in md
    assert "### machine:venice-1500-maritime-trade" in md
    assert "- tensions: none recorded" in md
    assert "corpus manifest: `sha256:" in md


def test_markdown_is_reproducible_for_an_unchanged_corpus() -> None:
    digests = D.build_corpus_digest([_CARD])
    assert D.render_markdown(digests) == D.render_markdown(digests)


def test_jsonl_round_trips_through_load() -> None:
    digests = D.build_corpus_digest([_CARD, {"id": "machine:z", "description": _TENSIONS_LITERAL}])
    manifest = D.corpus_manifest_hash(digests)
    manifest_back, digests_back = D.load_jsonl(D.render_jsonl(digests, manifest))
    assert manifest_back == manifest
    assert [d.id for d in digests_back] == [d.id for d in digests]
    assert len(digests_back[1].tensions) == 2


def test_jsonl_skips_malformed_lines() -> None:
    text = D.render_jsonl(D.build_corpus_digest([_CARD])) + "{not json\n\n"
    _, digests = D.load_jsonl(text)
    assert len(digests) == 1


def test_context_index_is_one_line_per_card() -> None:
    digests = D.build_corpus_digest([_CARD, {"id": "machine:z"}])
    index = D.render_context_index(digests)
    lines = index.splitlines()
    assert lines[0].startswith("CORPUS INDEX — 2 Machine Cards")
    assert sum(1 for line in lines if line.startswith("machine:")) == 2


def test_context_index_respects_its_character_budget() -> None:
    digests = D.build_corpus_digest(
        [{**_CARD, "id": f"machine:card-{i:03d}"} for i in range(50)]
    )
    index = D.render_context_index(digests, max_chars=500)
    assert len(index) < 1200  # header excluded from the body budget
    assert "omitted for length" in index


# --- the Kedro node --------------------------------------------------------- #


def test_digest_node_returns_markdown_and_jsonl() -> None:
    md, jsonl = digest_node([_CARD])
    assert md.startswith("# Prime Radiant — corpus digest")
    first_line = json.loads(jsonl.splitlines()[0])
    assert first_line["type"] == "manifest"
    assert first_line["card_count"] == 1
    assert json.loads(jsonl.splitlines()[1])["id"] == _CARD["id"]


def test_digest_node_handles_an_empty_corpus() -> None:
    md, jsonl = digest_node([])
    assert "cards: 0" in md
    assert json.loads(jsonl.splitlines()[0])["card_count"] == 0
