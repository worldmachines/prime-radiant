"""Tests for scripts/migrate_state_variable_units.py (DATA_DICTIONARY §9.2 step A).

Covers: the closed vocabulary, the dictionary-unit lookup through the alias
map, the prose-head unit reader and its same-scale exemption, the planned
edit's shape (block and flow, card level and snapshot level), the refusal
guard that proves nothing but `unit`/`note` moved, and the fact that the
corpus on disk is now migrated (idempotence).
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import migrate_state_variable_units as m  # noqa: E402

CARD = """state_variables:
  - name: legibility
    value: 0.5
    unit: "normalized index -- deliberately LOW"
    canon_flag: "[CANON]"
    sources:
      - author: A
        work: B
    wave_source: w
  - name: pluralism_index
    value: 2.0
    unit: bits
    canon_flag: "[CANON]"
    sources: [{author: A, work: B}]
    wave_source: w
phase_snapshots:
  - state_variables:
      - {name: eci, value: 1.0, unit: "z-score against the 1990 cohort", canon_flag: "[CANON]", sources: [{author: A, work: B}], wave_source: w}
"""


def test_declared_unit_resolves_aliases():
    assert m.declared_unit("legibility_coverage") == "fraction"
    assert m.declared_unit("legibility") == "fraction"          # via STATE_VAR_ALIAS_MAP
    assert m.declared_unit("energy_rate_density") == "erg/s/g"
    assert m.declared_unit("not_a_variable") is None


def test_prose_head_unit_reads_only_the_head():
    assert m.prose_head_unit("normalized index — whatever") == "normalized_index"
    assert m.prose_head_unit("count (distinct families)") == "count"
    assert m.prose_head_unit("z-score against the 1990 cohort") == "sigma"
    # a unit word deep in the sentence is commentary, not a unit claim
    assert m.prose_head_unit("share of output relative to the 1970 count") == "fraction"
    assert m.prose_head_unit("institutional_pathways") is None


def test_contradiction_is_a_different_scale_not_a_gloss():
    gloss = m.Change("c", (), "legibility_coverage", "normalized index — x",
                     "fraction", "normalized_index")
    assert gloss.mismatched and not gloss.contradicts
    real = m.Change("c", (), "energy_rate_density", "normalized index — x",
                    "erg/s/g", "normalized_index")
    assert real.mismatched and real.contradicts


def test_plan_and_apply_move_prose_and_set_the_dictionary_unit():
    planned = m.plan(CARD, "fixture.yaml")
    assert [(c.name, c.new_unit, c.where) for _, c in planned] == [
        ("legibility", "fraction", "card"),
        ("eci", "sigma", "snapshot"),
    ]
    out = m.apply(CARD, planned)
    doc = yaml.safe_load(out)
    card_sv = doc["state_variables"]
    assert card_sv[0]["unit"] == "fraction"
    assert card_sv[0]["note"] == "normalized index -- deliberately LOW"
    assert card_sv[1] == yaml.safe_load(CARD)["state_variables"][1]   # `bits` untouched
    snap_sv = doc["phase_snapshots"][0]["state_variables"][0]
    assert (snap_sv["unit"], snap_sv["note"]) == ("sigma", "z-score against the 1990 cohort")
    assert m.diff_problems(yaml.safe_load(CARD), doc) == []


def test_diff_problems_catches_anything_else():
    before = yaml.safe_load(CARD)
    after = yaml.safe_load(m.apply(CARD, m.plan(CARD, "fixture.yaml")))
    after["state_variables"][0]["value"] = 0.6
    assert m.diff_problems(before, after) == ["$.state_variables[0].value: 0.5 → 0.6"]

    silent = yaml.safe_load(CARD)
    silent["state_variables"][0]["unit"] = "fraction"      # rewritten, prose dropped
    assert m.diff_problems(before, silent) == [
        "$.state_variables[0].unit: rewritten without moving the prose to note"]


def test_corpus_on_disk_is_already_migrated():
    """Step A ran; every `unit` on disk is now a closed-vocabulary token."""
    offenders = []
    for path in sorted(m.CARDS_DIR.glob("*.yaml")):
        text = path.read_text(encoding="utf-8")
        for node in m.yaml_edit.find_state_variable_nodes(text):
            unit = node.data.get("unit")
            if isinstance(unit, str) and unit not in m.CLOSED_UNITS:
                offenders.append(f"{path.name}: {node.data.get('name')} = {unit!r}")
    assert offenders == []
