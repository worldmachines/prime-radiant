"""Sealing a prophecy into the Divergence Ledger (WS3 + plan §15.2, §18.2).

Every test writes to a registry under ``tmp_path``. The project's real ledger
(``data/ledger/registry.jsonl``) is append-only and committed — a test must
never touch it, so ``registry_path`` is always explicit here and the sandbox
fixture also repoints the project root.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from prime_radiant.divergence import chain
from prime_radiant.divergence.register import (
    STATUS_PUBLISHED,
    STATUS_VAULTED,
    AlreadySealedError,
    entry_from_trace,
    load_sealed,
)
from prime_radiant.trunk.api import ask
from prime_radiant.trunk.prophecy import ProphecyContextAssembler, horizon_year_for
from tests.test_prophecy_head import (  # noqa: F401 — fixtures + helpers
    _ARMED_BRIEF,
    _LOADING_SIGNAL,
    _RUPTURING_SIGNAL,
    _script,
    _sidecar_block,
    prophecy_db,
    sandbox,
)


def _ask(sandbox: Path, conn, *, sidecar: str | None = None, **kwargs):
    return ask(
        "What is loading under Venetian trade?",
        head="prophecy",
        conn=conn,
        adapter=_script(sidecar=sidecar) if sidecar is not None else _script(),
        root=sandbox,
        pivot_year=1650,
        context_assembler=ProphecyContextAssembler(brief_id=_ARMED_BRIEF),
        **kwargs,
    )


def _armed_block() -> str:
    """A sidecar whose triggers quote the fixture brief's armed conditions."""
    return _sidecar_block(
        trigger_conditions=[
            {"signal": _LOADING_SIGNAL, "threshold": "one deposition", "currently_armed": False},
            {"signal": _RUPTURING_SIGNAL, "threshold": "one republic", "currently_armed": False},
        ]
    )


# --------------------------------------------------------------------------- #
# Sealing is opt-in                                                            #
# --------------------------------------------------------------------------- #


def test_a_prophecy_run_seals_nothing_by_default(sandbox, prophecy_db) -> None:
    result = _ask(sandbox, prophecy_db)

    assert "divergence_seal" not in result.sidecar
    assert not (sandbox / "data" / "ledger" / "registry.jsonl").exists()


def test_seal_true_writes_one_linked_record(sandbox, prophecy_db) -> None:
    registry = sandbox / "ledger.jsonl"
    result = _ask(
        sandbox,
        prophecy_db,
        seal=True,
        seal_options={"registry_path": registry, "entry_id": "prophecy:test:1"},
    )

    sealed = load_sealed(registry)
    assert len(sealed) == 1
    record = sealed[0]
    assert record.entry_id == "prophecy:test:1"
    assert record.head == "prophecy"
    assert record.register == "delphic"
    assert record.kind == "prophecy"
    assert chain.verify_chain(registry).ok

    receipt = result.sidecar["divergence_seal"]
    assert receipt["seq"] == 1
    assert receipt["content_hash"] == record.content_hash


def test_the_seal_carries_the_trigger_set_window_and_atlas_view(
    sandbox, prophecy_db
) -> None:
    """§18.2 — a sealed prophecy records how it was arrived at."""
    registry = sandbox / "ledger.jsonl"
    result = _ask(sandbox, prophecy_db, seal=True, seal_options={"registry_path": registry})
    record = load_sealed(registry)[0]

    assert [t["signal"] for t in record.trigger_conditions] == [
        t["signal"] for t in result.sidecar["trigger_conditions"]
    ]
    assert record.window["counterfactual_discriminator"]
    assert record.atlas_view == result.sidecar["atlas_view"]
    assert record.atlas_view.startswith("/atlas/?y=1650")
    assert record.grammar_id == "causal_chain"
    assert record.corpus_manifest_hash


# --------------------------------------------------------------------------- #
# The vault rule decides visibility, never whether the seal happens (§15.4)    #
# --------------------------------------------------------------------------- #


def test_an_unarmed_prophecy_is_sealed_vaulted_not_withheld(sandbox, prophecy_db) -> None:
    registry = sandbox / "ledger.jsonl"
    result = _ask(sandbox, prophecy_db, seal=True, seal_options={"registry_path": registry})

    assert result.sidecar["published"] is False
    record = load_sealed(registry)[0]
    assert record.status == STATUS_VAULTED
    assert record.shape == "conditional"
    assert record.armed_fraction < record.publish_threshold


def test_an_armed_prophecy_seals_published(sandbox, prophecy_db) -> None:
    registry = sandbox / "ledger.jsonl"
    result = _ask(
        sandbox,
        prophecy_db,
        sidecar=_armed_block(),
        seal=True,
        seal_options={"registry_path": registry},
    )

    assert result.sidecar["armed_fraction"] == 1.0
    record = load_sealed(registry)[0]
    assert record.status == STATUS_PUBLISHED
    assert record.armed_fraction == 1.0


def test_resealing_the_same_prophecy_is_refused(sandbox, prophecy_db) -> None:
    registry = sandbox / "ledger.jsonl"
    options = {"registry_path": registry, "entry_id": "prophecy:test:1"}
    _ask(sandbox, prophecy_db, seal=True, seal_options=options)

    with pytest.raises(AlreadySealedError):
        _ask(sandbox, prophecy_db, seal=True, seal_options=options)
    assert len(load_sealed(registry)) == 1


# --------------------------------------------------------------------------- #
# Review dates + the trace round trip                                          #
# --------------------------------------------------------------------------- #


def test_the_review_date_comes_from_the_composers_horizon(sandbox, prophecy_db) -> None:
    registry = sandbox / "ledger.jsonl"
    _ask(sandbox, prophecy_db, seal=True, seal_options={"registry_path": registry})
    assert load_sealed(registry)[0].review_date == "1700-01-01"  # sidecar horizon_year


def test_without_a_horizon_the_briefs_shortest_option_decides() -> None:
    class Result:
        sidecar = {"pivot_year": 1650, "brief": {"horizon_options": [30, 10]}}

    assert horizon_year_for(Result()) == 1660


def test_a_sealed_run_round_trips_through_its_own_trace(sandbox, prophecy_db) -> None:
    """§17.2: the trace alone rebuilds a sealable entry — no re-run."""
    registry = sandbox / "ledger.jsonl"
    result = _ask(sandbox, prophecy_db, seal=True, seal_options={"registry_path": registry})

    rebuilt = entry_from_trace(
        result.trace_path, entry_id="prophecy:test:2", review_date="1700-01-01"
    )
    assert rebuilt.text == result.text
    assert rebuilt.atlas_view == result.sidecar["atlas_view"]
    assert [t["signal"] for t in rebuilt.trigger_conditions] == [
        t["signal"] for t in result.sidecar["trigger_conditions"]
    ]
    assert rebuilt.grammar_id == "causal_chain"


def test_the_seal_is_recorded_in_the_trace(sandbox, prophecy_db) -> None:
    registry = sandbox / "ledger.jsonl"
    result = _ask(sandbox, prophecy_db, seal=True, seal_options={"registry_path": registry})
    rows = [
        json.loads(line)
        for line in Path(result.trace_path).read_text(encoding="utf-8").splitlines()
    ]
    final = next(row for row in rows if row["record"] == "final")
    assert final["sidecar"]["divergence_seal"]["status"] == STATUS_VAULTED


def test_a_run_with_nothing_to_judge_is_refused(sandbox, prophecy_db) -> None:
    """The trunk's 'no final answer' placeholder must never enter the ledger."""
    from prime_radiant.divergence.register import RegisterError
    from prime_radiant.reasoning.adapter import FakeAdapter, final_turn

    registry = sandbox / "ledger.jsonl"
    with pytest.raises(RegisterError, match="refusing to seal"):
        ask(
            "What is loading?",
            head="prophecy",
            conn=prophecy_db,
            adapter=FakeAdapter([final_turn("I cannot proceed.")]),
            root=sandbox,
            pivot_year=1650,
            context_assembler=ProphecyContextAssembler(brief_id=_ARMED_BRIEF),
            seal=True,
            seal_options={"registry_path": registry},
        )
    assert not registry.exists()
