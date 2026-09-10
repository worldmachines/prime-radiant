"""Tests for ``scripts/gate_cards.py`` and ``scripts/precommit_check_cards.py``.

A small synthetic corpus is written to ``tmp_path`` (four eras' worth of
cards, every edge kind the gate distinguishes) and each test mutates exactly
one thing, so every check has a passing and a failing case. The family-(2)
exemption gets both a positive (an inheritance edge whose window postdates the
dead target is NOT a failure) and a negative (the same window on a
concurrent-interaction kind IS one) — that exemption is the reason the gate
can run corpus-wide at all, and the 2026-08-27 sweep shows what happens when
its membership test is wrong.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import yaml

_SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


gate = _load("gate_cards")
precommit = _load("precommit_check_cards")


# --------------------------------------------------------------------------- #
# Fixture corpus                                                              #
# --------------------------------------------------------------------------- #

_SRC = [{"author": "Test Author", "work": "Test Work"}]

GOOD_DESC = """A test card. DISTINCT FROM machine:something-else: this one is a test.

## Tensions
- kind: legitimacy_debt
  counterparty: machine:mm-a
  claim: A claim.
  rupture_signal: A signal.
  phase: loading
- kind: zombie_load_bearing
  counterparty: machine:mm-c
  claim: Another claim.
  rupture_signal: Another signal.
  phase: latent
"""


def _sv() -> dict[str, Any]:
    return {
        "name": "regime",
        "value": "chaotic",
        "canon_flag": "[CANON]",
        "sources": _SRC,
        "wave_source": "wave-test",
    }


def _tp(name: str) -> dict[str, Any]:
    return {"name": name, "flow_type": "matter", "canon_flag": "[CANON]", "sources": _SRC}


def _card(stem: str, era: str, start: int, end: int | None, **over) -> dict[str, Any]:
    d: dict[str, Any] = {
        "id": f"machine:{stem}",
        "name": stem,
        "description": GOOD_DESC,
        "lifecycle_status": "proposed",
        "wave_source": "test",
        "canon_flag": "[CANON]",
        "sources": _SRC,
        "machine_type": "corporeal",
        "substrate": ["social"],
        "plasticity": "rigid",
        "has_interiority": True,
        "actant_type": "organization",
        "parent_machine": era,
        "phase_in_parent": "day",
        "world_machine_phase": "day",
        "pace_layer": "commerce",
        "regime": "complicated",
        "machine_lifespan": 250,
        "motor": None if era == "LM" else "pull",
        "t_active_start": start,
        "t_active_end": end,
        "inputs": [_tp("in")],
        "outputs": [_tp("out")],
        "state_variables": [_sv()],
        "couplings": [],
        "cross_era_couplings": [],
    }
    d.update(over)
    return d


def _cross(eid: str, target: str, kind: str, window: list, **over) -> dict[str, Any]:
    d = {
        "id": f"cross_era_coupling:{eid}",
        "target_id": target,
        "kind": kind,
        "path_type": "corporeal",
        "temporal_window": window,
        "strength": 0.7,
        "confidence": 0.8,
        "canon_flag": "[CANON]",
        "wave_source": "test",
    }
    d.update(over)
    return d


def _intra(eid: str, target: str, kind: str, window: list | None, **over) -> dict[str, Any]:
    d: dict[str, Any] = {
        "id": f"coupling:{eid}",
        "target_id": target,
        "kind": kind,
        "canon_flag": "[CANON]",
        "wave_source": "test",
    }
    if window is not None:
        d["temporal_window"] = window
    d.update(over)
    return d


def _snapshot(year_range: list[int]) -> dict[str, Any]:
    return {
        "id": "snap:test",
        "era": "MM",
        "phase": "day",
        "year_range": year_range,
        "regime": "complicated",
        "state_variables": [_sv()],
        "canon_flag": "[CANON]",
        "sources": _SRC,
        "wave_source": "test",
    }


def good_corpus() -> dict[str, dict[str, Any]]:
    """Five cards that pass every hard check.

    mm-a  MM 1500–1900   cross-era → dm-b (substrate_provision, [1850, 1900])
    mm-c  MM 1600–1700   intra → mm-a (customer_of, [1650, 1700])
    dm-b  DM 1850–open   cross-era → mm-a (substrate_provision, [1850, 1900])
    dm-e  DM 1900–open   cross-era → mm-a (adapted_inheritance, [1950, None])
                         — window AFTER mm-a's end: legal, family (2)
    lm-d  LM 2020–open   cross-era → mm-a, mm-c (inheritance kinds), dm-b
    """
    return {
        "mm-a": _card(
            "mm-a", "MM", 1500, 1900,
            cross_era_couplings=[_cross("a-b", "machine:dm-b", "substrate_provision", [1850, 1900])],
        ),
        "mm-c": _card(
            "mm-c", "MM", 1600, 1700,
            couplings=[_intra("c-a", "machine:mm-a", "customer_of", [1650, 1700])],
        ),
        "dm-b": _card(
            "dm-b", "DM", 1850, None,
            cross_era_couplings=[_cross("b-a", "machine:mm-a", "substrate_provision", [1850, 1900])],
        ),
        "dm-e": _card(
            "dm-e", "DM", 1900, None,
            cross_era_couplings=[_cross("e-a", "machine:mm-a", "adapted_inheritance", [1950, None])],
        ),
        "lm-d": _card(
            "lm-d", "LM", 2020, None,
            cross_era_couplings=[
                _cross("d-a", "machine:mm-a", "adapted_inheritance", [2020, None]),
                _cross("d-c", "machine:mm-c", "hostile_inheritance", [2020, None]),
                _cross("d-b", "machine:dm-b", "substrate_provision", [2020, None]),
            ],
        ),
    }


def write_corpus(root: Path, cards: dict[str, dict[str, Any]]) -> Path:
    d = root / "cards"
    d.mkdir(parents=True, exist_ok=True)
    for stem, card in cards.items():
        (d / f"{stem}.yaml").write_text(yaml.safe_dump(card, sort_keys=False), encoding="utf-8")
    return d


@pytest.fixture
def corpus_dir(tmp_path: Path) -> Path:
    return write_corpus(tmp_path, good_corpus())


def _run(cards_dir: Path, *targets: str, baseline: set[str] | None = None, all_cards: bool = False):
    return gate.run_gate(targets, cards_dir=cards_dir, all_cards=all_cards or not targets, baseline=baseline)


def _hard(cards_dir: Path, *targets: str) -> list[str]:
    return _run(cards_dir, *targets).hard


def _mutated(tmp_path: Path, stem: str, **fields) -> Path:
    cards = good_corpus()
    cards[stem].update(fields)
    return write_corpus(tmp_path, cards)


# --------------------------------------------------------------------------- #
# The good corpus is clean                                                    #
# --------------------------------------------------------------------------- #


def test_good_corpus_has_no_hard_failures(corpus_dir: Path) -> None:
    r = _run(corpus_dir)
    assert r.hard == []
    assert r.collection_ok
    assert r.ok and r.exit_code == 0
    assert r.corpus_cards == 5
    assert sorted(r.targets) == ["dm-b", "dm-e", "lm-d", "mm-a", "mm-c"]


def test_targets_accept_stem_prefixed_id_and_path(corpus_dir: Path) -> None:
    for ref in ("mm-a", "machine:mm-a", str(corpus_dir / "mm-a.yaml")):
        r = _run(corpus_dir, ref)
        assert r.targets == ["mm-a"], ref
        assert r.round_trip_ok == ["machine:mm-a"]


def test_missing_file_is_hard(corpus_dir: Path) -> None:
    assert _hard(corpus_dir, "nope") == ["nope: FILE MISSING"]


# --------------------------------------------------------------------------- #
# Check 1 — round trip                                                        #
# --------------------------------------------------------------------------- #


def test_round_trip_failure_is_hard_and_does_not_crash_the_run(tmp_path: Path) -> None:
    # An LM card with a motor is rejected by Pydantic (§12.1.2).
    d = _mutated(tmp_path, "lm-d", motor="push")
    r = _run(d)
    assert r.corpus_cards == 4
    assert any(h.startswith("lm-d: round-trip FAIL") for h in r.hard)
    # Cards that reference the broken one still gate; the bad one is just absent.
    assert "machine:lm-d" not in r.round_trip_ok


# --------------------------------------------------------------------------- #
# Check 2 — §8.1 arrow of time                                                #
# --------------------------------------------------------------------------- #


def test_window_before_own_start_is_hard(tmp_path: Path) -> None:
    d = _mutated(
        tmp_path, "dm-b",
        cross_era_couplings=[_cross("b-a", "machine:mm-a", "substrate_provision", [1700, 1900])],
    )
    assert any("§8.1 cross-era window 1700 < own start 1850" in h for h in _hard(d, "dm-b"))


def test_window_before_target_start_is_hard_even_for_inheritance(tmp_path: Path) -> None:
    # You cannot inherit from a machine before it exists; §8.1 is not exempted.
    d = _mutated(
        tmp_path, "dm-e",
        t_active_start=1400,
        cross_era_couplings=[_cross("e-a", "machine:mm-a", "adapted_inheritance", [1450, None])],
    )
    assert any("§8.1 cross-era window 1450 < target machine:mm-a start 1500" in h for h in _hard(d, "dm-e"))


def test_intra_era_window_is_scanned(tmp_path: Path) -> None:
    # The 3.v gate read `.t_from`, which Coupling lacks, so this was dead code.
    d = _mutated(
        tmp_path, "mm-c",
        couplings=[_intra("c-a", "machine:mm-a", "customer_of", [1400, 1700])],
    )
    assert any("§8.1 coupling t_from 1400 < target machine:mm-a start 1500" in h for h in _hard(d, "mm-c"))


# --------------------------------------------------------------------------- #
# Check 3 — empty window + the family-(2) exemption                           #
# --------------------------------------------------------------------------- #


def test_empty_window_on_concurrent_kind_is_hard(tmp_path: Path) -> None:
    # mm-a ends 1900; a substrate_provision window starting 1950 asserts an
    # overlap that never existed.
    d = _mutated(
        tmp_path, "dm-e",
        cross_era_couplings=[_cross("e-a", "machine:mm-a", "substrate_provision", [1950, None])],
    )
    assert any("EMPTY WINDOW cross-era 1950 > target machine:mm-a end 1900" in h for h in _hard(d, "dm-e"))


def test_empty_window_on_inheritance_kind_is_exempt(corpus_dir: Path) -> None:
    # dm-e → mm-a adapted_inheritance [1950, None] with mm-a dead since 1900:
    # the window marks the moment of inheriting. Zero failures.
    assert _hard(corpus_dir, "dm-e") == []


def test_own_end_side_is_also_exempt_for_inheritance(tmp_path: Path) -> None:
    # The edge authored on the dead ancestor pointing at its heir (Antwerp
    # 1500–1568 → Amsterdam Bourse, window 1602). Both sides are exempt.
    d = _mutated(
        tmp_path, "mm-c",
        couplings=[_intra("c-a", "machine:mm-a", "modeled_on", [1750, None])],  # mm-c ends 1700
    )
    hard = _hard(d, "mm-c")
    assert not any("EMPTY WINDOW" in h for h in hard), hard


def test_own_end_side_is_hard_for_concurrent_kind(tmp_path: Path) -> None:
    d = _mutated(
        tmp_path, "mm-c",
        couplings=[_intra("c-a", "machine:mm-a", "customer_of", [1750, None])],
    )
    assert any("EMPTY WINDOW coupling 1750 > OWN t_active_end 1700" in h for h in _hard(d, "mm-c"))


@pytest.mark.parametrize(
    "kind",
    [
        # (2a) — explicit
        "adapted_inheritance", "hostile_inheritance", "template_inheritance", "weak_inheritance",
        "descends_from", "succeeded_by", "successor_to_in_spirit", "succeeds_in_practice",
        # (2a) — by token, present in the corpus
        "acquired_inheritance", "institutional_descendant_of", "learned_society_successor_form_of",
        # (2b) — name-invisible; the 2026-08-27 sweep deleted these
        "modeled_on", "modelled_on", "tool_set_evolution_of", "instance_of",
    ],
)
def test_family_two_membership_positive(kind: str) -> None:
    assert gate.is_inheritance_family(kind)


@pytest.mark.parametrize(
    "kind",
    [
        "substrate_provision", "sublimation_coupling", "zombie_dependency", "parasitic_extraction",
        "parallel_class", "customer_of", "financed_by", "mutualistic_coupling",
        # per the schema block `precedes` is family (1); HANDOFF_2026-08-27 open
        # item #1 disputes that, but it is a corpus decision, not a gate one.
        "precedes",
    ],
)
def test_family_two_membership_negative(kind: str) -> None:
    assert not gate.is_inheritance_family(kind)


def test_family_two_accepts_enum_members() -> None:
    from prime_radiant.schema import CrossEraCouplingKind

    assert gate.is_inheritance_family(CrossEraCouplingKind.adapted_inheritance)
    assert gate.is_inheritance_family(CrossEraCouplingKind.tool_set_evolution_of)
    assert not gate.is_inheritance_family(CrossEraCouplingKind.substrate_provision)


# --------------------------------------------------------------------------- #
# Check 4 — §12.1.6 both directions                                           #
# --------------------------------------------------------------------------- #


def test_intra_era_coupling_across_eras_is_hard(tmp_path: Path) -> None:
    d = _mutated(
        tmp_path, "mm-c",
        couplings=[_intra("c-b", "machine:dm-b", "customer_of", None)],
    )
    assert any("intra-era coupling to machine:dm-b (parent DM != MM) -> must be cross_era" in h for h in _hard(d, "mm-c"))


def test_cross_era_coupling_within_era_is_hard_and_fails_collection(tmp_path: Path) -> None:
    d = _mutated(
        tmp_path, "dm-e",
        cross_era_couplings=[
            _cross("e-a", "machine:mm-a", "adapted_inheritance", [1950, None]),
            _cross("e-b", "machine:dm-b", "substrate_provision", [1900, None]),
        ],
    )
    r = _run(d, "dm-e")
    assert any("§12.1.6 cross-era coupling to machine:dm-b SAME parent DM" in h for h in r.hard)
    assert not r.collection_ok and "12.1.6" in (r.collection_error or "")
    assert r.exit_code == 1


# --------------------------------------------------------------------------- #
# Check 5 — kind / path_type are required (Pydantic gets there first)         #
# --------------------------------------------------------------------------- #


def test_missing_path_type_fails_round_trip(tmp_path: Path) -> None:
    edge = _cross("b-a", "machine:mm-a", "substrate_provision", [1850, 1900])
    del edge["path_type"]
    d = _mutated(tmp_path, "dm-b", cross_era_couplings=[edge])
    assert any(h.startswith("dm-b: round-trip FAIL") for h in _hard(d, "dm-b"))


# --------------------------------------------------------------------------- #
# Check 6 — §B.3 density                                                      #
# --------------------------------------------------------------------------- #


def test_dm_without_cross_era_to_mm_is_hard(tmp_path: Path) -> None:
    d = _mutated(tmp_path, "dm-b", cross_era_couplings=[])
    assert any("DM card needs >=1 on-disk cross-era coupling to MM (has 0)" in h for h in _hard(d, "dm-b"))


def test_lm_with_fewer_than_three_cross_era_is_hard(tmp_path: Path) -> None:
    cards = good_corpus()
    cards["lm-d"]["cross_era_couplings"] = cards["lm-d"]["cross_era_couplings"][:2]
    d = write_corpus(tmp_path, cards)
    assert any("LM card needs >=3 on-disk cross-era couplings (has 2)" in h for h in _hard(d, "lm-d"))


# --------------------------------------------------------------------------- #
# Check 7 — motor rules                                                       #
# --------------------------------------------------------------------------- #


def test_mm_motor_other_than_pull_is_soft(tmp_path: Path) -> None:
    d = _mutated(tmp_path, "mm-a", motor="push")
    r = _run(d, "mm-a")
    assert r.hard == []
    assert any("MM motor=push" in s for s in r.soft)


# --------------------------------------------------------------------------- #
# Check 8 — Tensions grammar                                                  #
# --------------------------------------------------------------------------- #


def _desc_with_tensions(block: str) -> str:
    return "DISTINCT FROM machine:x.\n\n## Tensions\n" + block


@pytest.mark.parametrize(
    "block, expected",
    [
        ("- kind: legitimacy_debt\n  counterparty: a\n  claim: c\n  rupture_signal: r\n  phase: latent\n",
         "Tensions has 1 entries (want 2-4)"),
        ("- kind: bogus\n  counterparty: a\n  claim: c\n  rupture_signal: r\n  phase: latent\n"
         "- kind: legitimacy_debt\n  counterparty: a\n  claim: c\n  rupture_signal: r\n  phase: latent\n",
         "bad tension kind 'bogus'"),
        ("- kind: legitimacy_debt\n  counterparty: a\n  claim: c\n  rupture_signal: r\n"
         "- kind: legitimacy_debt\n  counterparty: a\n  claim: c\n  rupture_signal: r\n  phase: latent\n",
         "Tensions missing 'phase:' (1 of 2)"),
        ("- kind: legitimacy_debt\n  counterparty: a\n  claim: c\n  rupture_signal: r\n  phase: melting\n"
         "- kind: legitimacy_debt\n  counterparty: a\n  claim: c\n  rupture_signal: r\n  phase: latent\n",
         "bad tension phase 'melting'"),
    ],
)
def test_tensions_grammar_failures(tmp_path: Path, block: str, expected: str) -> None:
    d = _mutated(tmp_path, "mm-a", description=_desc_with_tensions(block))
    assert any(expected in h for h in _hard(d, "mm-a"))


def test_missing_tensions_heading_is_hard(tmp_path: Path) -> None:
    d = _mutated(tmp_path, "mm-a", description="DISTINCT FROM machine:x. No tensions here.")
    assert "machine:mm-a: no '## Tensions' heading" in _hard(d, "mm-a")


# --------------------------------------------------------------------------- #
# Check 9 — DISTINCT FROM banner                                              #
# --------------------------------------------------------------------------- #


def test_missing_banner_is_hard(tmp_path: Path) -> None:
    d = _mutated(tmp_path, "mm-a", description=GOOD_DESC.replace("DISTINCT FROM", "distinct from"))
    assert "machine:mm-a: missing DISTINCT FROM banner" in _hard(d, "mm-a")


# --------------------------------------------------------------------------- #
# Check 10 — dangling targets are soft                                        #
# --------------------------------------------------------------------------- #


def test_dangling_targets_are_soft(tmp_path: Path) -> None:
    d = _mutated(
        tmp_path, "mm-c",
        couplings=[_intra("c-x", "machine:ghost", "customer_of", [1650, 1700])],
        cross_era_couplings=[_cross("c-y", "machine:phantom", "substrate_provision", [1650, 1700])],
    )
    r = _run(d, "mm-c")
    assert r.hard == []
    assert any("dangling coupling target machine:ghost" in s for s in r.soft)
    assert any("dangling cross-era target machine:phantom" in s for s in r.soft)


# --------------------------------------------------------------------------- #
# Check 11 — snapshots inside the lifespan                                    #
# --------------------------------------------------------------------------- #


def test_snapshot_past_end_is_hard(tmp_path: Path) -> None:
    d = _mutated(tmp_path, "mm-a", phase_snapshots=[_snapshot([1800, 1950])])
    assert any("snapshot year_range end 1950 > t_active_end 1900" in h for h in _hard(d, "mm-a"))


def test_snapshot_inside_lifespan_is_fine(tmp_path: Path) -> None:
    d = _mutated(tmp_path, "mm-a", phase_snapshots=[_snapshot([1800, 1900])])
    assert _hard(d, "mm-a") == []


# --------------------------------------------------------------------------- #
# Check 12 — empty cross_era_couplings with eligible targets is soft          #
# --------------------------------------------------------------------------- #


def test_empty_cross_era_with_eligible_targets_is_soft(tmp_path: Path) -> None:
    d = _mutated(tmp_path, "mm-a", cross_era_couplings=[])
    r = _run(d, "mm-a")
    assert r.hard == []
    assert any("cross_era_couplings is EMPTY but" in s and "machine:dm-b" in s for s in r.soft)


# --------------------------------------------------------------------------- #
# Baseline ratchet                                                            #
# --------------------------------------------------------------------------- #


def test_baseline_waives_exact_message_only(tmp_path: Path) -> None:
    d = _mutated(tmp_path, "mm-a", description=GOOD_DESC.replace("DISTINCT FROM", "x"))
    msg = "machine:mm-a: missing DISTINCT FROM banner"
    raw = _run(d, "mm-a")
    assert msg in raw.hard
    waived = _run(d, "mm-a", baseline={msg})
    assert waived.hard == [] and waived.waived == [msg] and waived.ok
    # A different card with the same defect is NOT waived.
    d2 = _mutated(tmp_path / "two", "mm-c", description=GOOD_DESC.replace("DISTINCT FROM", "x"))
    r2 = _run(d2, "mm-c", baseline={msg})
    assert "machine:mm-c: missing DISTINCT FROM banner" in r2.hard


def test_stale_baseline_entries_are_reported_under_all(corpus_dir: Path) -> None:
    r = _run(corpus_dir, baseline={"machine:mm-a: missing DISTINCT FROM banner"}, all_cards=True)
    assert r.ok
    assert r.stale_baseline == ["machine:mm-a: missing DISTINCT FROM banner"]
    # Per-card runs cannot judge staleness and must not claim it.
    r1 = _run(corpus_dir, "mm-c", baseline={"machine:mm-a: missing DISTINCT FROM banner"})
    assert r1.stale_baseline == []


def test_write_and_load_baseline_round_trip(tmp_path: Path) -> None:
    p = tmp_path / "baseline.json"
    gate.write_baseline(p, ["b: y", "a: x", "a: x"], corpus_cards=2)
    data = json.loads(p.read_text())
    assert data["hard"] == ["a: x", "b: y"] and data["corpus_cards"] == 2
    assert gate.load_baseline(p) == {"a: x", "b: y"}
    assert gate.load_baseline(tmp_path / "absent.json") == set()
    assert gate.load_baseline(None) == set()


def test_repo_baseline_is_well_formed_and_only_names_known_check_kinds() -> None:
    """The committed ratchet: every entry must be a message this gate can emit.

    A stray entry would silently waive nothing (harmless) — but a *rewritten*
    message format would silently un-waive 397 legacy failures and turn CI red
    for a reason nobody changed. Pin the coupling here.
    """
    if not gate.DEFAULT_BASELINE.exists():
        pytest.skip("no baseline committed")
    entries = gate.load_baseline(gate.DEFAULT_BASELINE)
    known = ("missing DISTINCT FROM banner", "-> must be cross_era", "Tensions missing")
    unknown = [e for e in entries if not any(k in e for k in known)]
    assert unknown == [], unknown


# --------------------------------------------------------------------------- #
# CLI                                                                         #
# --------------------------------------------------------------------------- #


def test_cli_requires_targets_or_all(capsys) -> None:
    assert gate.main([]) == 2


def test_cli_exit_codes_and_json(corpus_dir: Path, tmp_path: Path, capsys) -> None:
    assert gate.main(["--cards-dir", str(corpus_dir), "--all", "--no-baseline"]) == 0
    capsys.readouterr()

    bad = _mutated(tmp_path / "bad", "dm-b", cross_era_couplings=[])
    assert gate.main(["--cards-dir", str(bad), "dm-b", "--no-baseline", "--json"]) == 1
    out = json.loads(capsys.readouterr().out)
    assert out["exit_code"] == 1 and out["ok"] is False
    assert any("DM card needs >=1" in h for h in out["hard"])
    assert out["collection"] == "PASS"
    assert out["targets"] == ["dm-b"]


def test_cli_write_baseline_then_green(tmp_path: Path, capsys) -> None:
    bad = _mutated(tmp_path, "dm-b", cross_era_couplings=[])
    b = tmp_path / "b.json"
    assert gate.main(["--cards-dir", str(bad), "--all", "--baseline", str(b), "--write-baseline"]) == 0
    assert b.exists()
    assert gate.main(["--cards-dir", str(bad), "--all", "--baseline", str(b)]) == 0
    out = capsys.readouterr().out
    assert "WAIVED by baseline (1)" in out
    # --write-baseline without --all is a usage error, not a silent snapshot.
    assert gate.main(["--cards-dir", str(bad), "dm-b", "--write-baseline"]) == 2


# --------------------------------------------------------------------------- #
# The real corpus (integration — the whole point of the workstream)           #
# --------------------------------------------------------------------------- #


@pytest.mark.skipif(not gate.CARDS_DIR.exists(), reason="corpus not checked out")
def test_real_corpus_is_green_under_the_baseline() -> None:
    """What CI runs. If this fails, either a card regressed or the baseline
    was edited — both are findings, never reasons to weaken the test."""
    r = gate.run_gate([], cards_dir=gate.CARDS_DIR, all_cards=True,
                      baseline=gate.load_baseline(gate.DEFAULT_BASELINE))
    assert r.collection_ok, r.collection_error
    assert r.hard == [], r.hard[:20]


@pytest.mark.skipif(not gate.CARDS_DIR.exists(), reason="corpus not checked out")
def test_real_corpus_has_no_empty_window_failures_after_exemption() -> None:
    """The family-(2) exemption is what makes a corpus-wide gate possible:
    before it, 126 legitimate inheritance edges were reported as hard."""
    r = gate.run_gate([], cards_dir=gate.CARDS_DIR, all_cards=True, baseline=None)
    assert not any("EMPTY WINDOW" in h for h in r.hard), [h for h in r.hard if "EMPTY WINDOW" in h][:10]


# --------------------------------------------------------------------------- #
# The pre-commit entrypoint                                                   #
# --------------------------------------------------------------------------- #


def test_precommit_passes_a_clean_card(corpus_dir: Path, capsys) -> None:
    rc = precommit.check_cards([str(corpus_dir / "mm-a.yaml")], cards_dir=corpus_dir, baseline_path=None)
    assert rc == 0
    assert "precommit: PASS" in capsys.readouterr().out


def test_precommit_blocks_a_defective_card(tmp_path: Path, capsys) -> None:
    """Acceptance: a card with a known defect cannot be committed."""
    d = _mutated(tmp_path, "dm-b", cross_era_couplings=[
        _cross("b-a", "machine:mm-a", "substrate_provision", [1950, None]),  # empty window
    ])
    rc = precommit.check_cards([str(d / "dm-b.yaml")], cards_dir=d, baseline_path=None)
    assert rc == 1
    out = capsys.readouterr()
    assert "commit blocked" in out.out and "EMPTY WINDOW" in out.out
    assert "precommit: FAIL" in out.err


def test_precommit_blocks_a_card_that_breaks_the_collection(tmp_path: Path) -> None:
    d = _mutated(tmp_path, "dm-e", cross_era_couplings=[
        _cross("e-b", "machine:dm-b", "substrate_provision", [1900, None]),  # same era
    ])
    assert precommit.check_cards([str(d / "dm-e.yaml")], cards_dir=d, baseline_path=None) == 1


def test_precommit_refuses_files_outside_cards_dir(corpus_dir: Path, tmp_path: Path) -> None:
    stray = tmp_path / "stray.yaml"
    stray.write_text("a: 1\n")
    assert precommit.check_cards([str(stray)], cards_dir=corpus_dir, baseline_path=None) == 2


def test_precommit_no_files_is_a_noop(corpus_dir: Path) -> None:
    assert precommit.check_cards([], cards_dir=corpus_dir, baseline_path=None) == 0


def test_precommit_yaml_syntax(tmp_path: Path) -> None:
    good = tmp_path / "good.yaml"
    good.write_text("a: [1, 2]\n")
    bad = tmp_path / "bad.yaml"
    bad.write_text("a: [1, 2\nb: :\n")
    assert precommit.check_yaml_syntax([str(good)]) == 0
    assert precommit.check_yaml_syntax([str(good), str(bad)]) == 1
    assert precommit.check_yaml_syntax([str(tmp_path / "absent.yaml")]) == 1


def test_precommit_alias_drift(corpus_dir: Path, tmp_path: Path, capsys) -> None:
    aliases = tmp_path / "aliases"
    aliases.mkdir()
    # Empty alias files against a corpus with authors → drift.
    assert precommit.check_aliases(cards_dir=corpus_dir, aliases_dir=aliases) == 1
    assert "test-author" in capsys.readouterr().out
    # Bootstrap them the way scripts/bootstrap_aliases.py would, then no drift.
    bs = precommit._load_bootstrap_module()
    cards = precommit._load_raw_cards(corpus_dir)
    for name, ex in (("authors", bs._extract_authors), ("tools", bs._extract_tools),
                     ("commodities", bs._extract_commodities)):
        bs._write_yaml(aliases / f"{name}.yaml", bs._merge({}, ex(cards)))
    assert precommit.check_aliases(cards_dir=corpus_dir, aliases_dir=aliases) == 0


def test_precommit_cli_modes(corpus_dir: Path, tmp_path: Path) -> None:
    assert precommit.main([str(corpus_dir / "mm-c.yaml"), "--cards-dir", str(corpus_dir), "--no-baseline"]) == 0
    good = tmp_path / "g.yaml"
    good.write_text("k: v\n")
    assert precommit.main(["--yaml-syntax", str(good)]) == 0


@pytest.mark.skipif(not gate.CARDS_DIR.exists(), reason="corpus not checked out")
def test_precommit_real_aliases_have_no_drift() -> None:
    """What the hook and CI run: conf/base/aliases must match the cards."""
    assert precommit.check_aliases() == 0


# --------------------------------------------------------------------------- #
# --targets: the coupling-target lister (smoke report 3.w, A5)                 #
# --------------------------------------------------------------------------- #


def test_targets_report_classifies_every_other_card(tmp_path):
    """lm-d (LM 2020–open) against the good corpus: dm-b and dm-e are co-live,
    mm-a (ends 1900) and mm-c (ends 1700) can only take a family-2 kind."""
    d = write_corpus(tmp_path, good_corpus())
    rep = gate.targets_report("lm-d", cards_dir=d)

    assert rep["card"] == "machine:lm-d" and rep["parent_machine"] == "LM"
    rows = {r["id"]: r for r in rep["targets"]}
    assert set(rows) == {"machine:mm-a", "machine:mm-c", "machine:dm-b", "machine:dm-e"}
    assert all(r["relation"] == "cross_era" for r in rows.values())

    assert rows["machine:dm-b"]["co_liveness"] is True
    assert rows["machine:dm-b"]["window_start"] == 2020
    assert rows["machine:dm-b"]["window_end"] is None      # both open-ended
    assert rows["machine:dm-b"]["family2_required"] is False

    assert rows["machine:mm-a"]["co_liveness"] is False
    assert rows["machine:mm-a"]["window_end"] == 1900
    assert rows["machine:mm-a"]["family2_required"] is True
    assert "no co-liveness" in rows["machine:mm-a"]["note"]

    assert rep["counts"] == {"cross_era_co_live": 2, "cross_era_family2_only": 2,
                             "intra_era_co_live": 0, "intra_era_family2_only": 0}


def test_targets_report_separates_intra_era_from_cross_era(tmp_path):
    """§12.1.6: the era decides which list an edge must live in."""
    d = write_corpus(tmp_path, good_corpus())
    rows = {r["id"]: r for r in gate.targets_report("dm-e", cards_dir=d)["targets"]}
    assert rows["machine:dm-b"]["relation"] == "intra_era"      # DM → DM
    assert rows["machine:mm-a"]["relation"] == "cross_era"      # DM → MM
    # mm-a ends exactly when dm-e starts: a one-year window still exists
    assert rows["machine:mm-a"]["co_liveness"] is True
    assert rows["machine:mm-a"]["window_start"] == rows["machine:mm-a"]["window_end"] == 1900


def test_targets_report_names_the_family_2_allowlist_it_shares_with_check_3(tmp_path):
    d = write_corpus(tmp_path, good_corpus())
    rep = gate.targets_report("lm-d", cards_dir=d)
    assert set(rep["inheritance_family_kinds"]) == set(gate.INHERITANCE_FAMILY_KINDS)
    assert all(gate.is_inheritance_family(k) for k in rep["inheritance_family_kinds"])


def test_the_lister_and_check_12_agree_on_eligibility(tmp_path):
    """Both read ``target_rows``; a target the lister calls eligible is exactly
    a target the gate's empty-cross_era_couplings check would name."""
    d = write_corpus(tmp_path, good_corpus())
    corpus = gate.load_all(d)
    m = corpus.by_stem["lm-d"]
    from_lister = {r.id for r in gate.target_rows(m, corpus.index)
                   if r.relation == "cross_era" and r.co_liveness}
    assert from_lister == set(gate._eligible_cross_era_targets(m, corpus.index))


def test_targets_says_so_when_no_window_is_computable():
    """``t_active_start`` is required by the schema today, so this is a guard
    rather than a corpus case — but a lister that silently called an
    uncomputable window "eligible" would send an author down a dead end."""
    def _stub(cid, era, start, end):
        return SimpleNamespace(id=cid, parent_machine=era,
                               t_active_start=start, t_active_end=end)

    src = _stub("machine:src", "DM", None, None)
    index = {"machine:tgt": _stub("machine:tgt", "MM", None, 1900), "machine:src": src}
    row = gate.target_rows(src, index)[0]
    assert row.window_start is None and row.co_liveness is False
    assert row.family2_required is True and "not computable" in row.note
    assert gate._eligible_cross_era_targets(src, index) == []


def test_targets_cli_prints_the_groups_and_exits_zero(tmp_path, capsys):
    d = write_corpus(tmp_path, good_corpus())
    rc = gate.main(["--targets", "lm-d", "--cards-dir", str(d)])
    out = capsys.readouterr().out
    assert rc == 0
    assert "machine:lm-d" in out and "CROSS-ERA, co-liveness window exists (2)" in out
    assert "CROSS-ERA, family-2 kinds only (2)" in out
    assert "adapted_inheritance" in out          # the allowlist is printed for the author


def test_targets_cli_json(tmp_path, capsys):
    d = write_corpus(tmp_path, good_corpus())
    assert gate.main(["--targets", "machine:lm-d", "--cards-dir", str(d), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["card"] == "machine:lm-d" and len(payload["targets"]) == 4


def test_targets_cli_unknown_card_is_an_argument_error(tmp_path, capsys):
    d = write_corpus(tmp_path, good_corpus())
    assert gate.main(["--targets", "no-such-card", "--cards-dir", str(d)]) == 2
    assert "no card" in capsys.readouterr().err
