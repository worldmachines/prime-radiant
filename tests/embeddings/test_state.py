"""Tests for the deterministic state_emb."""

from __future__ import annotations

from prime_radiant.embeddings.state import (
    CANONICAL_23,
    STATE_EMB_DIM,
    compute_state_emb_for_card,
    compute_state_emb_for_snapshot,
)


def _snapshot(**overrides) -> dict:
    base = {
        "id": "snap-test",
        "era": "MM",
        "phase": "day",
        "year_range": [1300, 1500],
        "regime": "complicated",
        "state_variables": [
            {
                "name": "legibility_coverage",
                "value": 0.72,
                "normalization_range": [0.0, 1.0],
            },
            {
                "name": "opp_strength",
                "value": 0.88,
                "normalization_range": [0.0, 1.0],
            },
        ],
    }
    base.update(overrides)
    return base


def _card(**overrides) -> dict:
    base = {
        "id": "machine:venice-1500",
        "t_active_start": 1000,
        "t_active_end": 1797,
        "parent_machine": "MM",
        "phase_in_parent": "day",
        "phase_snapshots": [_snapshot()],
        "notable_instances": [],
    }
    base.update(overrides)
    return base


def test_snapshot_emb_has_53_dims():
    vec = compute_state_emb_for_snapshot(_snapshot(), _card(), ref_year=2026)
    assert len(vec) == STATE_EMB_DIM


def test_state_var_block_normalisation():
    """A value at the upper bound normalises to 1.0; mask bit = 1."""
    snap = _snapshot(
        state_variables=[
            {
                "name": "legibility_coverage",
                "value": 1.0,
                "normalization_range": [0.0, 1.0],
            }
        ]
    )
    vec = compute_state_emb_for_snapshot(snap, _card(), ref_year=2026)
    idx = CANONICAL_23.index("legibility_coverage")
    mask_idx = len(CANONICAL_23) + 3 + 3 + 1 + idx
    assert vec[idx] == 1.0
    assert vec[mask_idx] == 1.0


def test_state_var_value_outside_range_clamps():
    snap = _snapshot(
        state_variables=[
            {
                "name": "print_titles_per_capita",
                "value": 15.0,
                "normalization_range": [0.0, 10.0],
            }
        ]
    )
    vec = compute_state_emb_for_snapshot(snap, _card(), ref_year=2026)
    idx = CANONICAL_23.index("print_titles_per_capita")
    assert vec[idx] == 1.0  # clamped


def test_missing_state_var_zero_with_mask_zero():
    snap = _snapshot(state_variables=[])
    vec = compute_state_emb_for_snapshot(snap, _card(), ref_year=2026)
    for i, _ in enumerate(CANONICAL_23):
        assert vec[i] == 0.0
        mask_idx = len(CANONICAL_23) + 3 + 3 + 1 + i
        assert vec[mask_idx] == 0.0


def test_era_one_hot():
    snap = _snapshot(era="DM")
    vec = compute_state_emb_for_snapshot(snap, _card(), ref_year=2026)
    era_block = vec[len(CANONICAL_23) : len(CANONICAL_23) + 3]
    assert era_block == [0.0, 1.0, 0.0]  # MM, DM, LM


def test_phase_one_hot_dawn():
    snap = _snapshot(phase="dawn")
    vec = compute_state_emb_for_snapshot(snap, _card(), ref_year=2026)
    phase_block = vec[len(CANONICAL_23) + 3 : len(CANONICAL_23) + 6]
    assert phase_block == [1.0, 0.0, 0.0]


def test_non_canonical_phase_all_zeros():
    snap = _snapshot(phase="gramsci_gap")
    vec = compute_state_emb_for_snapshot(snap, _card(), ref_year=2026)
    phase_block = vec[len(CANONICAL_23) + 3 : len(CANONICAL_23) + 6]
    assert phase_block == [0.0, 0.0, 0.0]


def test_currency_index_position():
    """The single currency_index dim sits at index 23+3+3 = 29."""
    card = _card(
        organizational_history=[{"year_end": 2020}],
        tool_set_generations=[{"year_range": [2010, 2020]}],
        notable_instances=[
            {"t_active_end": None},
            {"t_active_end": None},
            {"t_active_end": None},
        ],
    )
    snap = _snapshot()
    vec = compute_state_emb_for_snapshot(snap, card, ref_year=2026)
    ci_idx = len(CANONICAL_23) + 3 + 3
    assert 0.0 <= vec[ci_idx] <= 1.0
    # Tools + org + instances signals all maxed → currency_index 1.0
    assert vec[ci_idx] == 1.0


def test_card_emb_uses_latest_snapshot_le_ref_year():
    card = _card(
        phase_snapshots=[
            _snapshot(id="early", year_range=[1000, 1300], era="MM", phase="dawn"),
            _snapshot(id="mid", year_range=[1300, 1500], era="MM", phase="day"),
            _snapshot(id="late", year_range=[1500, 1797], era="MM", phase="dusk"),
        ],
    )
    vec_2026 = compute_state_emb_for_card(card, ref_year=2026)
    phase_block = vec_2026[len(CANONICAL_23) + 3 : len(CANONICAL_23) + 6]
    assert phase_block == [0.0, 0.0, 1.0]  # dusk

    vec_1350 = compute_state_emb_for_card(card, ref_year=1350)
    phase_block_1350 = vec_1350[len(CANONICAL_23) + 3 : len(CANONICAL_23) + 6]
    assert phase_block_1350 == [0.0, 1.0, 0.0]  # day


def test_card_emb_without_snapshots_uses_card_level_era_phase():
    card = _card(phase_snapshots=[])
    vec = compute_state_emb_for_card(card, ref_year=2026)
    assert len(vec) == STATE_EMB_DIM
    era_block = vec[len(CANONICAL_23) : len(CANONICAL_23) + 3]
    assert era_block == [1.0, 0.0, 0.0]  # MM
    # All state_var dims and masks are zero.
    for i in range(len(CANONICAL_23)):
        assert vec[i] == 0.0


def test_boolean_state_var_value_coerced():
    snap = _snapshot(
        state_variables=[
            {
                "name": "fiat_progress_credibility",
                "value": True,
                "normalization_range": [0.0, 1.0],
            }
        ]
    )
    vec = compute_state_emb_for_snapshot(snap, _card(), ref_year=2026)
    idx = CANONICAL_23.index("fiat_progress_credibility")
    assert vec[idx] == 1.0


def test_no_normalization_range_defaults_to_unit_interval():
    snap = _snapshot(
        state_variables=[
            {"name": "opp_strength", "value": 0.5}  # no normalization_range
        ]
    )
    vec = compute_state_emb_for_snapshot(snap, _card(), ref_year=2026)
    idx = CANONICAL_23.index("opp_strength")
    assert vec[idx] == 0.5
