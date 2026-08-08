"""P1–P5, the DM→LM hold-out predictions, as sealed ledger entries (plan §8).

The load-bearing tests here are the **fidelity** ones: a sealed prediction that
does not match its source is worse than no seal at all, so the question text and
resolution criteria are checked against ``findings.md`` verbatim (whitespace
normalized, since the source hard-wraps). If someone edits either side, these
fail rather than the ledger quietly drifting from the research record.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone

import pytest

from prime_radiant.divergence import chain, holdout, register
from prime_radiant.divergence.register import STATUS_PUBLISHED

FIXED_NOW = datetime(2026, 8, 8, 12, 0, 0, tzinfo=timezone.utc)


def _norm(text: str) -> str:
    """Collapse whitespace so hard-wrapped source matches unwrapped strings."""
    return re.sub(r"\s+", " ", text).strip()


@pytest.fixture(scope="module")
def source_text() -> str:
    return holdout.source_path().read_text(encoding="utf-8")


@pytest.fixture
def entries():
    return holdout.build_entries()


# --------------------------------------------------------------------------- #
# Fidelity to the research record                                              #
# --------------------------------------------------------------------------- #


def test_the_source_file_exists():
    assert holdout.source_path().is_file(), (
        "P1–P5's source of record is missing; the seal would be unanchored"
    )


def test_all_five_items_are_present(entries):
    assert [e.sidecar["item"] for e in entries] == ["P1", "P2", "P3", "P4", "P5"]


def test_question_text_is_verbatim_from_the_source(entries, source_text):
    haystack = _norm(source_text)
    for entry in entries:
        assert _norm(entry.text) in haystack, (
            f"{entry.sidecar['item']}'s question text does not appear in "
            f"{holdout.SOURCE_FILE}"
        )


def test_resolution_criteria_are_verbatim_from_the_source(entries, source_text):
    haystack = _norm(source_text)
    for entry in entries:
        for criterion in entry.resolution_criteria:
            assert _norm(criterion) in haystack, (
                f"{entry.sidecar['item']}'s resolution criteria do not appear in "
                f"{holdout.SOURCE_FILE}"
            )


def test_probabilities_match_the_aggregation_table(entries):
    """findings.md §4: P1 0.40, P2 0.30, P3 0.25, P4 0.20, P5 0.20."""
    assert [e.probability for e in entries] == [0.40, 0.30, 0.25, 0.20, 0.20]


def test_review_dates_match_the_stated_resolution_years(entries):
    assert [e.horizon_year for e in entries] == [2030, 2032, 2040, 2040, 2032]
    for entry in entries:
        assert entry.review_date == f"{entry.horizon_year}-12-31", (
            "a 'by YEAR' claim resolves at the end of that year"
        )


def test_long_horizon_items_carry_the_relaxed_brier_band(entries):
    """findings.md:199 — P3 and P4 (2040) relax to ≤0.19; P1/P5 keep ≤0.16."""
    bands = {
        e.sidecar["item"]: next(
            b["value"] for b in e.tolerance_bands if b["metric"] == "brier_score"
        )
        for e in entries
    }
    assert bands == {"P1": 0.16, "P2": 0.16, "P3": 0.19, "P4": 0.19, "P5": 0.16}


def test_every_item_carries_quantitative_bands_beyond_the_brier_score(entries):
    for entry in entries:
        substantive = [b for b in entry.tolerance_bands if b["metric"] != "brier_score"]
        assert substantive, f"{entry.sidecar['item']} has no checkable threshold"


def test_source_digest_pins_the_findings_file():
    digest = holdout.source_digest()
    assert re.fullmatch(r"[0-9a-f]{64}", digest)
    for entry in holdout.build_entries():
        assert entry.source["sha256"] == digest
        assert entry.source["file"] == str(holdout.SOURCE_FILE)


def test_entries_predate_the_corpus_and_say_so(entries):
    """No corpus manifest hash is invented for predictions that predate the KG."""
    for entry in entries:
        assert entry.corpus_manifest_hash is None
        assert entry.source["kind"] == "research_findings"


# --------------------------------------------------------------------------- #
# Honest provenance                                                            #
# --------------------------------------------------------------------------- #


def test_cited_cards_actually_exist_on_disk(entries):
    """Never cite an id the KG does not have — that would fake the provenance."""
    cards_dir = holdout.source_path().parents[3] / "data" / "01_raw" / "cards"
    on_disk = set()
    for path in cards_dir.glob("*.yaml"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("id: machine:"):
                on_disk.add(line.removeprefix("id: ").strip())
                break
    for entry in entries:
        for card_id in entry.cited_card_ids:
            assert card_id in on_disk, f"{card_id} is cited but has no card"


def test_unresolved_names_are_preserved_rather_than_guessed(entries):
    for entry in entries:
        assert entry.sidecar["seed_cards_as_written"], "source names must survive"
        if not entry.cited_card_ids:
            assert entry.sidecar["reconciliation_notes"], (
                "an item citing nothing must say why"
            )


def test_p1_and_p5_flag_their_missing_target_cards(entries):
    by_item = {e.sidecar["item"]: e for e in entries}
    for item in ("P1", "P5"):
        assert by_item[item].sidecar["target_card_present"] is False
        assert any(
            "no card on disk" in note
            for note in by_item[item].sidecar["reconciliation_notes"]
        )


def test_p2_p3_p4_cite_their_target_cards(entries):
    by_item = {e.sidecar["item"]: e for e in entries}
    for item in ("P2", "P3", "P4"):
        entry = by_item[item]
        assert entry.sidecar["target_machine_id"] in entry.cited_card_ids


# --------------------------------------------------------------------------- #
# Sealing                                                                      #
# --------------------------------------------------------------------------- #


def test_all_five_seal_as_dated_and_published(tmp_path):
    registry = tmp_path / "registry.jsonl"
    sealed = holdout.seal_holdout(registry_path=registry, now=FIXED_NOW)

    assert len(sealed) == 5
    for record in sealed:
        assert record.shape == "dated"
        assert record.armed_fraction is None
        assert record.status == STATUS_PUBLISHED, (
            "a dated prediction must not be vaulted by an arithmetic zero "
            "(plan §8 says register P1–P5 immediately)"
        )
        assert record.vault_rule == register.VAULT_NOT_APPLICABLE_DATED
    assert chain.verify_chain(registry).count == 5


def test_no_item_carries_a_fabricated_discriminator(tmp_path):
    """The source states none; §15.1 must not be back-filled with invention."""
    registry = tmp_path / "registry.jsonl"
    for record in holdout.seal_holdout(registry_path=registry, now=FIXED_NOW):
        assert record.window is None


def test_sealing_is_re_runnable(tmp_path):
    registry = tmp_path / "registry.jsonl"
    holdout.seal_holdout(registry_path=registry, now=FIXED_NOW)
    again = holdout.seal_holdout(registry_path=registry, now=FIXED_NOW)

    assert again == []
    assert chain.verify_chain(registry).count == 5, "re-running doubled the ledger"


def test_sealed_items_come_due_at_their_horizon(tmp_path):
    from prime_radiant.divergence.review import review

    registry = tmp_path / "registry.jsonl"
    verdicts = tmp_path / "verdicts.jsonl"
    holdout.seal_holdout(registry_path=registry, now=FIXED_NOW)

    early = review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=datetime(2029, 1, 1, tzinfo=timezone.utc),
        dry_run=True,
    )
    assert early.due_count == 0

    at_2031 = review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=datetime(2031, 1, 1, tzinfo=timezone.utc),
        dry_run=True,
    )
    assert [v.entry_id for v in at_2031.verdicts] == ["holdout:p1-open-inference-2030"]

    at_2041 = review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=datetime(2041, 1, 1, tzinfo=timezone.utc),
        dry_run=True,
    )
    assert at_2041.due_count == 5


def test_review_of_a_holdout_item_records_the_missing_discriminator(tmp_path):
    from prime_radiant.divergence.review import (
        CAVEAT_NO_DISCRIMINATOR,
        CAVEAT_SALIENCE_UNAVAILABLE,
        review,
    )

    registry = tmp_path / "registry.jsonl"
    verdicts = tmp_path / "verdicts.jsonl"
    holdout.seal_holdout(registry_path=registry, now=FIXED_NOW)

    report = review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=datetime(2031, 1, 1, tzinfo=timezone.utc),
        dry_run=True,
    )
    caveats = report.verdicts[0].caveats
    assert CAVEAT_NO_DISCRIMINATOR in caveats
    assert CAVEAT_SALIENCE_UNAVAILABLE in caveats


def test_cli_dry_run_writes_nothing(tmp_path, capsys):
    registry = tmp_path / "registry.jsonl"
    assert holdout.main(["--registry", str(registry), "--dry-run"]) == 0
    assert not registry.exists()
    assert "P1" in capsys.readouterr().out


def test_cli_seals(tmp_path, capsys):
    registry = tmp_path / "registry.jsonl"
    assert holdout.main(["--registry", str(registry), "--now", FIXED_NOW.isoformat()]) == 0
    assert len(register.load_sealed(registry)) == 5
    assert "sealed seq=1" in capsys.readouterr().out
