"""Tests for `scripts/backfill_coupling_direction.py`.

Two things must hold or the backfill is worse than useless:

1. The MIRROR-IMAGE inference rule. `substrate_provision`'s active party is the
   OLDER endpoint (the provider); `parasitic_extraction`'s is the NEWER endpoint
   (the extractor). The same temporal relation therefore yields OPPOSITE values.
   Getting this backwards would write 433 confidently wrong directions.
2. The edit is a surgical line insertion. Cards are hand-authored and heavily
   commented; a reformatting rewrite of 276 files is not an acceptable diff.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest
import yaml

_SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "backfill_coupling_direction.py"
_spec = importlib.util.spec_from_file_location("backfill_coupling_direction", _SCRIPT)
assert _spec and _spec.loader
bf = importlib.util.module_from_spec(_spec)
sys.modules["backfill_coupling_direction"] = bf
_spec.loader.exec_module(bf)


# --------------------------------------------------------------------------- #
# 1. The inference rule                                                       #
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    "kind, source_start, target_start, expected",
    [
        # substrate_provision — the ACTIVE party is the PROVIDER, i.e. the older.
        # Guide position: edge on the newer dependent, target is the older provider.
        ("substrate_provision", 2001, 1450, "target_to_source"),
        # The other position: edge on the older provider, target is the dependent.
        ("substrate_provision", 1882, 2006, "source_to_target"),
        # parasitic_extraction — the ACTIVE party is the EXTRACTOR, i.e. the newer.
        # Edge on the newer extractor pointing at the older victim.
        ("parasitic_extraction", 2022, 1850, "source_to_target"),
        # Edge on the older victim pointing at the newer extractor.
        ("parasitic_extraction", 1913, 2007, "target_to_source"),
    ],
)
def test_inference_rule(kind, source_start, target_start, expected):
    assert bf.infer_direction(kind, source_start, target_start) == expected


def test_the_two_kinds_are_mirror_images():
    """Same temporal relation, opposite answers. This is the whole subtlety."""
    for src, tgt in ((2000, 1900), (1900, 2000)):
        assert bf.infer_direction("substrate_provision", src, tgt) != bf.infer_direction(
            "parasitic_extraction", src, tgt
        )


def test_only_adjudicated_kinds_are_enabled_by_default():
    """The other five direction-sensitive kinds have documented era rules but
    unadjudicated splits — enabling them silently would be a scope leak."""
    assert set(bf.DEFAULT_KINDS) == {"substrate_provision", "parasitic_extraction"}
    assert set(bf.ACTIVE_PARTY_ERA) == set(bf.DEFAULT_KINDS)


# --------------------------------------------------------------------------- #
# 2. Planning: indeterminates, idempotency, conflicts, intra-era              #
# --------------------------------------------------------------------------- #


def _card(card_id: str, start, cross=(), intra=()) -> dict:
    return {
        "id": card_id,
        "t_active_start": start,
        "cross_era_couplings": list(cross),
        "couplings": list(intra),
    }


def _corpus(*cards) -> "bf.Corpus":
    c = bf.Corpus()
    for card in cards:
        c.cards[card["id"]] = card
        c.path_of[card["id"]] = Path(f"{card['id'].split(':')[-1]}.yaml")
    return c


def _edge(eid, target, kind="substrate_provision", **over):
    e = {"id": eid, "target_id": target, "kind": kind}
    e.update(over)
    return e


def test_indeterminate_cases_are_never_guessed():
    corpus = _corpus(
        _card("machine:a", 1900, cross=[
            _edge("e:equal", "machine:b"),        # equal start years
            _edge("e:missing", "machine:c"),      # target has no start year
            _edge("e:dangling", "machine:zzz"),   # target not in corpus
        ]),
        _card("machine:b", 1900),
        _card("machine:c", None),
    )
    outcomes = {d.coupling_id: d for d in bf.plan(corpus, ["substrate_provision"])}
    for eid in ("e:equal", "e:missing", "e:dangling"):
        assert outcomes[eid].outcome == "indeterminate", eid
        assert outcomes[eid].value is None, eid
        assert outcomes[eid].reason


def test_already_set_is_idempotent_and_disagreement_is_a_conflict():
    corpus = _corpus(
        _card("machine:new", 2000, cross=[
            _edge("e:agree", "machine:old", relation_direction="target_to_source"),
            _edge("e:disagree", "machine:old", relation_direction="source_to_target"),
        ]),
        _card("machine:old", 1800),
    )
    got = {d.coupling_id: d for d in bf.plan(corpus, ["substrate_provision"])}
    assert got["e:agree"].outcome == "already-set"
    assert got["e:disagree"].outcome == "conflict"
    # A conflict must never be silently overwritten.
    assert got["e:disagree"].existing == "source_to_target"


def test_intra_era_couplings_are_reported_but_never_written():
    corpus = _corpus(
        _card("machine:new", 2000, intra=[_edge("e:intra", "machine:old")]),
        _card("machine:old", 1800),
    )
    got = bf.plan(corpus, ["substrate_provision"])
    assert [d.outcome for d in got] == ["intra-era-skipped"]
    assert got[0].value is None


# --------------------------------------------------------------------------- #
# 3. The edit is surgical                                                     #
# --------------------------------------------------------------------------- #


SAMPLE = """\
id: machine:sample-1900
t_active_start: 1900
couplings:
  - id: coupling:intra
    target_id: machine:peer
    kind: substrate_provision  # intra-era, must NOT be touched
cross_era_couplings:
  # a hand-written comment that must survive
  - id: cross-era:one
    target_id: machine:older-1450
    kind: substrate_provision
    path_type: semiotic
    observable_signal: >-
      A block scalar whose body mentions kind: substrate_provision and
      id: cross-era:decoy — neither may be mistaken for a real field.
    wave_source: wave-test
  - id: cross-era:two
    target_id: machine:newer-2000
    kind: parasitic_extraction
    path_type: semiotic
    wave_source: wave-test
phase_snapshots: []
"""


def test_apply_to_text_inserts_one_line_per_edge_and_changes_nothing_else():
    updated, written = bf.apply_to_text(
        SAMPLE,
        {"cross-era:one": "target_to_source", "cross-era:two": "target_to_source"},
    )
    assert written == {"cross-era:one", "cross-era:two"}

    before_lines = SAMPLE.splitlines()
    after_lines = updated.splitlines()
    added = [ln for ln in after_lines if ln not in before_lines]
    assert added == [
        "    relation_direction: target_to_source",
        "    relation_direction: target_to_source",
    ]
    assert len(after_lines) == len(before_lines) + 2
    # Every original line survives, in order.
    assert [ln for ln in after_lines if ln in before_lines] == before_lines
    assert "# a hand-written comment that must survive" in updated
    assert "# intra-era, must NOT be touched" in updated


def test_apply_to_text_places_the_field_on_the_right_edge():
    updated, _ = bf.apply_to_text(SAMPLE, {"cross-era:two": "source_to_target"})
    data = yaml.safe_load(updated)
    edges = {e["id"]: e for e in data["cross_era_couplings"]}
    assert edges["cross-era:two"]["relation_direction"] == "source_to_target"
    assert "relation_direction" not in edges["cross-era:one"]
    # The block scalar's decoy `kind:` / `id:` lines did not attract an insertion.
    assert "decoy" in edges["cross-era:one"]["observable_signal"]
    assert data["couplings"][0].get("relation_direction") is None


def test_apply_to_text_is_idempotent():
    once, _ = bf.apply_to_text(SAMPLE, {"cross-era:one": "target_to_source"})
    twice, written = bf.apply_to_text(once, {"cross-era:one": "target_to_source"})
    assert twice == once
    assert written == set()


def test_semantic_guard_rejects_an_edit_that_changes_anything_else():
    before = yaml.safe_load(SAMPLE)
    good, _ = bf.apply_to_text(SAMPLE, {"cross-era:one": "target_to_source"})
    assert bf._semantic_delta_is_only_direction(before, yaml.safe_load(good))

    tampered = yaml.safe_load(good)
    tampered["cross_era_couplings"][0]["strength"] = 0.1
    assert not bf._semantic_delta_is_only_direction(before, tampered)


# --------------------------------------------------------------------------- #
# 4. Dry run is the default                                                   #
# --------------------------------------------------------------------------- #


def test_dry_run_is_the_default_and_writes_nothing(tmp_path, capsys):
    (tmp_path / "sample.yaml").write_text(SAMPLE)
    (tmp_path / "older.yaml").write_text(
        "id: machine:older-1450\nt_active_start: 1450\n"
    )
    (tmp_path / "newer.yaml").write_text(
        "id: machine:newer-2000\nt_active_start: 2000\n"
    )
    digest_before = (tmp_path / "sample.yaml").read_text()

    rc = bf.main(["--cards-dir", str(tmp_path)])
    assert rc == 0
    assert (tmp_path / "sample.yaml").read_text() == digest_before
    out = capsys.readouterr().out
    assert "DRY RUN" in out
    assert "nothing written" in out
