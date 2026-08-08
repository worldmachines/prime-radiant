"""The periodic review pass (WS3 review half, plan §8 + §15.1 + §15.4).

Both intake seams are injected, so nothing here reaches the network or a DB.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

import pytest

from prime_radiant.divergence import chain, register, review
from prime_radiant.divergence.review import (
    CAVEAT_CRITERIA_UNDETERMINED,
    CAVEAT_DISCRIMINATOR_UNANSWERED,
    CAVEAT_NO_DISCRIMINATOR,
    CAVEAT_NO_INTAKE,
    CAVEAT_SALIENCE_UNAVAILABLE,
    CAVEAT_VAULTED_AT_SEAL,
    DISC_SUPPORTS_CAUSAL,
    DISC_UNANSWERED,
    DISC_WOULD_HAVE_ANYWAY,
    PENDING,
    RENDERED_IRRELEVANT,
    RIGHT,
    WRONG,
    Outcome,
    SalienceReading,
)

NOW = datetime(2030, 6, 1, tzinfo=timezone.utc)
SEAL_TIME = datetime(2026, 8, 8, tzinfo=timezone.utc)

DISCRIMINATOR = (
    "compare the outcome against machines carrying the same variable on a "
    "different trajectory"
)


@pytest.fixture
def ledger(tmp_path):
    return tmp_path / "registry.jsonl", tmp_path / "verdicts.jsonl"


def seal_one(registry_path, **overrides):
    fields = {
        "entry_id": "test:p1",
        "text": "Open-weight inference exceeds half of production traffic.",
        "review_date": "2030-01-01",
        "corpus_manifest_hash": "manifest-1",
        "resolution_criteria": [">50% of global production AI inference traffic"],
        "tolerance_bands": [{"metric": "brier_score", "relation": "<=", "value": 0.16}],
        "window": {"counterfactual_discriminator": DISCRIMINATOR},
        "cited_card_ids": ["machine:hyperscaler-cloud-platform-class"],
    }
    fields.update(overrides)
    return register.seal(
        register.LedgerEntry.model_validate(fields),
        registry_path=registry_path,
        now=SEAL_TIME,
    )


def outcome_of(**kwargs):
    return lambda record: Outcome(**kwargs)


def salience_of(**kwargs):
    return lambda record: SalienceReading(**kwargs)


# --------------------------------------------------------------------------- #
# Verdict logic                                                                #
# --------------------------------------------------------------------------- #


def test_criteria_met_is_right(ledger):
    registry, _ = ledger
    record = seal_one(registry)
    verdict = review.judge(
        record,
        now=NOW,
        salience_lookup=salience_of(status="alive"),
        outcome_lookup=outcome_of(criteria_met=True, observed={"share": 0.6}),
    )
    assert verdict["verdict"] == RIGHT
    assert verdict["observed"] == {"share": 0.6}
    assert verdict["miss_analysis"] is None


def test_criteria_unmet_is_wrong(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry),
        now=NOW,
        salience_lookup=salience_of(status="alive"),
        outcome_lookup=outcome_of(criteria_met=False, observed={"share": 0.1}),
    )
    assert verdict["verdict"] == WRONG


def test_no_intake_is_pending_not_a_guess(ledger):
    """Silence is not a verdict — §8's intake is manual and may be empty."""
    registry, _ = ledger
    verdict = review.judge(seal_one(registry), now=NOW)
    assert verdict["verdict"] == PENDING
    assert CAVEAT_NO_INTAKE in verdict["caveats"]


def test_unresolved_outcome_is_pending(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry), now=NOW, outcome_lookup=outcome_of(resolved=False)
    )
    assert verdict["verdict"] == PENDING


def test_evidence_without_a_determination_is_pending(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry),
        now=NOW,
        outcome_lookup=outcome_of(
            criteria_met=None, evidence=[{"source": "s", "note": "ambiguous"}]
        ),
    )
    assert verdict["verdict"] == PENDING
    assert CAVEAT_CRITERIA_UNDETERMINED in verdict["caveats"]


def test_outcome_notes_are_appended_to_the_rationale(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry),
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=True, notes="Confirmed by two sources."),
    )
    assert "Confirmed by two sources." in verdict["rationale"]


# --------------------------------------------------------------------------- #
# The irrelevance test (§8) — the verdict that makes it a Divergence Ledger    #
# --------------------------------------------------------------------------- #


def test_collapsed_salience_beats_correctness(ledger):
    """RENDERED_IRRELEVANT applies "regardless of correctness" (§8)."""
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry),
        now=NOW,
        salience_lookup=salience_of(
            status="collapsed", value=0.01, threshold=0.1, rationale="nobody asks"
        ),
        outcome_lookup=outcome_of(criteria_met=True),
    )
    assert verdict["verdict"] == RENDERED_IRRELEVANT
    assert verdict["salience"]["value"] == 0.01
    assert "nobody asks" in verdict["rationale"]


def test_collapsed_salience_also_beats_being_wrong(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry),
        now=NOW,
        salience_lookup=salience_of(status="collapsed"),
        outcome_lookup=outcome_of(criteria_met=False),
    )
    assert verdict["verdict"] == RENDERED_IRRELEVANT
    assert verdict["miss_analysis"] is None, (
        "an irrelevant entry is not a miss — there is nothing to learn about "
        "a question that stopped mattering"
    )


def test_alive_salience_adds_no_caveat(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry),
        now=NOW,
        salience_lookup=salience_of(status="alive", value=0.7),
        outcome_lookup=outcome_of(criteria_met=True),
    )
    assert CAVEAT_SALIENCE_UNAVAILABLE not in verdict["caveats"]


# --------------------------------------------------------------------------- #
# The salience-unavailable fallback (WS2 is not built)                         #
# --------------------------------------------------------------------------- #


def test_default_salience_lookup_reports_unavailable(ledger):
    registry, _ = ledger
    reading = review.default_salience_lookup(seal_one(registry))
    assert reading.status == "unavailable"
    assert "WS2" in (reading.rationale or "")


def test_unavailable_salience_falls_back_to_correctness_with_a_caveat(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry), now=NOW, outcome_lookup=outcome_of(criteria_met=True)
    )
    assert verdict["verdict"] == RIGHT, "correctness-only fallback"
    assert CAVEAT_SALIENCE_UNAVAILABLE in verdict["caveats"]
    assert verdict["salience"]["status"] == "unavailable"
    assert "WS2" in verdict["salience"]["rationale"], (
        "a reader must be able to tell 'not irrelevant' from 'never checked'"
    )


def test_salience_lookup_accepts_a_bare_status_string(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry),
        now=NOW,
        salience_lookup=lambda r: "collapsed",
        outcome_lookup=outcome_of(criteria_met=True),
    )
    assert verdict["verdict"] == RENDERED_IRRELEVANT


def test_lookups_accept_plain_mappings(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry),
        now=NOW,
        salience_lookup=lambda r: {"status": "alive"},
        outcome_lookup=lambda r: {"criteria_met": False},
    )
    assert verdict["verdict"] == WRONG


def test_an_unusable_lookup_value_raises(ledger):
    registry, _ = ledger
    with pytest.raises(TypeError):
        review.judge(seal_one(registry), now=NOW, salience_lookup=lambda r: 42)


# --------------------------------------------------------------------------- #
# The §15.1 counterfactual discriminator                                       #
# --------------------------------------------------------------------------- #


def test_the_discriminator_question_is_asked_at_verdict_time(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry),
        now=NOW,
        outcome_lookup=outcome_of(
            criteria_met=True,
            discriminator_answer="the control group did not move",
            discriminator_answer_state=DISC_SUPPORTS_CAUSAL,
        ),
    )
    disc = verdict["discriminator"]
    assert disc["question"] == DISCRIMINATOR
    assert disc["asked"] is True
    assert disc["answer"] == "the control group did not move"
    assert disc["answer_state"] == DISC_SUPPORTS_CAUSAL
    assert CAVEAT_DISCRIMINATOR_UNANSWERED not in verdict["caveats"]


def test_a_right_verdict_with_an_unanswered_discriminator_is_caveated(ledger):
    """Correct, but we do not know the mechanism is why (§15.1's fourth problem)."""
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry), now=NOW, outcome_lookup=outcome_of(criteria_met=True)
    )
    assert verdict["verdict"] == RIGHT
    assert verdict["discriminator"]["answer_state"] == DISC_UNANSWERED
    assert CAVEAT_DISCRIMINATOR_UNANSWERED in verdict["caveats"]


def test_would_have_happened_anyway_is_recorded_without_flipping_the_verdict(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry),
        now=NOW,
        outcome_lookup=outcome_of(
            criteria_met=True, discriminator_answer_state=DISC_WOULD_HAVE_ANYWAY
        ),
    )
    assert verdict["verdict"] == RIGHT
    assert verdict["discriminator"]["answer_state"] == DISC_WOULD_HAVE_ANYWAY


def test_an_entry_with_no_sealed_discriminator_says_so(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry, window=None),
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=True),
    )
    assert verdict["discriminator"]["asked"] is False
    assert verdict["discriminator"]["question"] is None
    assert CAVEAT_NO_DISCRIMINATOR in verdict["caveats"]


def test_an_unknown_answer_state_is_downgraded_to_inconclusive(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry),
        now=NOW,
        outcome_lookup=outcome_of(
            criteria_met=True, discriminator_answer_state="totally-sure-honest"
        ),
    )
    assert verdict["discriminator"]["answer_state"] == review.DISC_INCONCLUSIVE


def test_the_window_closing_condition_travels_with_the_verdict(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(
            registry,
            window={
                "counterfactual_discriminator": DISCRIMINATOR,
                "closing_condition": "the trajectory re-normalizes",
            },
        ),
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=True),
    )
    assert verdict["discriminator"]["window_closing_condition"] == (
        "the trajectory re-normalizes"
    )


# --------------------------------------------------------------------------- #
# Failure as material (§15.4)                                                  #
# --------------------------------------------------------------------------- #


def test_wrong_emits_a_structured_miss_analysis(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry),
        now=NOW,
        outcome_lookup=outcome_of(
            criteria_met=False,
            observed={"share": 0.12},
            what_diverged="the prime mover saturated two decades early",
            implicated_card_ids=["machine:hyperscaler-cloud-platform-class"],
            implicated_claims=["claim:7"],
        ),
    )
    miss = verdict["miss_analysis"]
    assert miss is not None
    assert miss["what_diverged"] == "the prime mover saturated two decades early"
    assert miss["observed"] == {"share": 0.12}
    assert miss["expected"]["resolution_criteria"] == [
        ">50% of global production AI inference traffic"
    ]
    assert miss["expected"]["tolerance_bands"][0]["value"] == 0.16
    assert miss["implicated_card_ids"] == ["machine:hyperscaler-cloud-platform-class"]
    assert miss["implicated_claims"] == ["claim:7"]
    assert miss["corpus_manifest_hash"] == "manifest-1"


def test_miss_analysis_points_into_the_proposal_lifecycle(ledger):
    """§8: misses feed card revisions through the existing lifecycle, human-gated."""
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry), now=NOW, outcome_lookup=outcome_of(criteria_met=False)
    )
    miss = verdict["miss_analysis"]
    assert "§14.1" in miss["next_step"]
    assert "auto-merge" in miss["next_step"]
    assert "never deleted" in miss["retention"], "§15.4: never bury a WRONG entry"


def test_miss_analysis_falls_back_to_the_sealed_citations(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(registry), now=NOW, outcome_lookup=outcome_of(criteria_met=False)
    )
    assert verdict["miss_analysis"]["implicated_card_ids"] == [
        "machine:hyperscaler-cloud-platform-class"
    ]


def test_miss_analysis_lifts_prime_movers_and_tensions_from_the_sidecar(ledger):
    registry, _ = ledger
    verdict = review.judge(
        seal_one(
            registry,
            sidecar={"prime_movers": ["pm:memory-bandwidth"], "tensions": ["t:1"]},
        ),
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=False),
    )
    miss = verdict["miss_analysis"]
    assert miss["implicated_prime_movers"] == ["pm:memory-bandwidth"]
    assert miss["implicated_tensions"] == ["t:1"]


def test_only_wrong_emits_a_miss_analysis(ledger):
    registry, _ = ledger
    record = seal_one(registry)
    for lookup, expected in [
        (outcome_of(criteria_met=True), RIGHT),
        (review.default_outcome_lookup, PENDING),
    ]:
        verdict = review.judge(record, now=NOW, outcome_lookup=lookup)
        assert verdict["verdict"] == expected
        assert verdict["miss_analysis"] is None


# --------------------------------------------------------------------------- #
# The pass                                                                     #
# --------------------------------------------------------------------------- #


def test_only_due_entries_are_reviewed(ledger):
    registry, verdicts = ledger
    seal_one(registry, entry_id="due", review_date="2029-01-01", text="due one")
    seal_one(registry, entry_id="later", review_date="2040-01-01", text="later one")

    report = review.review(registry_path=registry, verdicts_path=verdicts, now=NOW)
    assert report.due_count == 1
    assert [v.entry_id for v in report.verdicts] == ["due"]


def test_verdicts_append_to_their_own_hash_chain(ledger):
    registry, verdicts = ledger
    seal_one(registry, entry_id="a", text="one")
    seal_one(registry, entry_id="b", text="two")

    review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=True),
    )
    report = chain.verify_chain(verdicts)
    assert report.ok and report.count == 2


def test_a_verdict_binds_to_the_sealed_content_hash(ledger):
    registry, verdicts = ledger
    sealed = seal_one(registry)
    report = review.review(registry_path=registry, verdicts_path=verdicts, now=NOW)
    assert report.verdicts[0].entry_content_hash == sealed.content_hash
    assert report.verdicts[0].entry_seq == sealed.seq


def test_closed_entries_are_not_rejudged(ledger):
    registry, verdicts = ledger
    seal_one(registry)
    first = review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=True),
    )
    assert first.counts == {RIGHT: 1}

    second = review.review(registry_path=registry, verdicts_path=verdicts, now=NOW)
    assert second.verdicts == []
    assert second.skipped_closed == 1


def test_pending_entries_come_back_next_pass(ledger):
    registry, verdicts = ledger
    seal_one(registry)
    review.review(registry_path=registry, verdicts_path=verdicts, now=NOW)

    second = review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=True),
    )
    assert [v.verdict for v in second.verdicts] == [RIGHT]
    assert chain.verify_chain(verdicts).count == 2, "the PENDING record still stands"


def test_rereview_appends_rather_than_overwrites(ledger):
    registry, verdicts = ledger
    seal_one(registry)
    review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=False),
    )
    review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=True),
        rereview_closed=True,
    )
    rows = chain.load_records(verdicts)
    assert [r["verdict"] for r in rows] == [WRONG, RIGHT]
    assert rows[0]["miss_analysis"] is not None, "the original miss is not erased"


def test_a_vaulted_entry_is_still_reviewed_and_flagged(ledger):
    registry, verdicts = ledger
    seal_one(
        registry,
        shape="conditional",
        trigger_conditions=[{"condition": "c1", "currently_armed": False}],
    )
    report = review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=True),
    )
    assert report.verdicts[0].verdict == RIGHT
    assert CAVEAT_VAULTED_AT_SEAL in report.verdicts[0].caveats


def test_review_clock_is_injectable(ledger):
    registry, verdicts = ledger
    seal_one(registry, review_date="2030-01-01")
    early = review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=datetime(2029, 1, 1, tzinfo=timezone.utc),
    )
    assert early.due_count == 0
    late = review.review(registry_path=registry, verdicts_path=verdicts, now=NOW)
    assert late.due_count == 1
    assert late.verdicts[0].reviewed_at == "2030-06-01T00:00:00+00:00"


# --------------------------------------------------------------------------- #
# Dry run                                                                      #
# --------------------------------------------------------------------------- #


def test_dry_run_writes_nothing(ledger):
    registry, verdicts = ledger
    seal_one(registry)
    report = review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=True),
        dry_run=True,
    )
    assert report.dry_run
    assert len(report.verdicts) == 1
    assert not verdicts.exists(), "dry run created the verdicts file"


def test_dry_run_shows_what_would_be_appended(ledger):
    """Chain fields link against the real tip, so the preview is exact."""
    registry, verdicts = ledger
    seal_one(registry, entry_id="a", text="one")
    seal_one(registry, entry_id="b", text="two")

    preview = review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=True),
        dry_run=True,
    )
    assert [v.seq for v in preview.verdicts] == [1, 2]
    assert preview.verdicts[0].prev_hash == chain.GENESIS_HASH
    assert preview.verdicts[1].prev_hash == preview.verdicts[0].record_hash

    real = review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=True),
    )
    assert [v.record_hash for v in real.verdicts] == [
        v.record_hash for v in preview.verdicts
    ], "the dry run predicted the actual records byte-for-byte"


def test_dry_run_after_existing_verdicts_continues_the_chain(ledger):
    registry, verdicts = ledger
    seal_one(registry, entry_id="a", text="one")
    review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=False),
    )
    seal_one(registry, entry_id="b", text="two")
    preview = review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=True),
        dry_run=True,
    )
    assert [v.seq for v in preview.verdicts] == [2]


# --------------------------------------------------------------------------- #
# Synthetic slate + CLI                                                        #
# --------------------------------------------------------------------------- #


def test_synthetic_slate_exercises_every_verdict():
    now = datetime(2026, 8, 8, tzinfo=timezone.utc)
    report = review.review(
        records=review.synthetic_records(now),
        verdicts_path="/nonexistent/verdicts.jsonl",
        now=now,
        salience_lookup=review.synthetic_salience_lookup,
        outcome_lookup=review.synthetic_outcome_lookup,
        dry_run=True,
    )
    assert report.counts == {RIGHT: 1, WRONG: 1, RENDERED_IRRELEVANT: 1, PENDING: 1}
    assert report.due_count == 4, "the not-due synthetic entry is excluded"


def test_cli_synthetic_dry_run_prints_and_writes_nothing(tmp_path, capsys):
    verdicts = tmp_path / "verdicts.jsonl"
    code = review.main(
        [
            "--synthetic",
            "--verdicts", str(verdicts),
            "--now", "2026-08-08T00:00:00+00:00",
        ]
    )
    assert code == 0
    assert not verdicts.exists()

    captured = capsys.readouterr()
    rows = [json.loads(line) for line in captured.out.strip().splitlines()]
    assert [r["verdict"] for r in rows] == [RIGHT, WRONG, RENDERED_IRRELEVANT, PENDING]
    assert "dry run — nothing written" in captured.err


def test_cli_reviews_a_real_registry(ledger, capsys):
    registry, verdicts = ledger
    seal_one(registry)
    code = review.main(
        [
            "--registry", str(registry),
            "--verdicts", str(verdicts),
            "--now", "2030-06-01T00:00:00+00:00",
        ]
    )
    assert code == 0
    assert chain.verify_chain(verdicts).count == 1
    assert json.loads(capsys.readouterr().out.strip())["verdict"] == PENDING


def test_cli_verify_checks_the_verdicts_chain(ledger, capsys):
    registry, verdicts = ledger
    seal_one(registry)
    review.review(registry_path=registry, verdicts_path=verdicts, now=NOW)
    assert review.main(["--verdicts", str(verdicts), "--verify"]) == 0
    assert "chain intact" in capsys.readouterr().out


def test_cli_verify_reports_tampered_verdicts(ledger, capsys):
    registry, verdicts = ledger
    seal_one(registry)
    review.review(
        registry_path=registry,
        verdicts_path=verdicts,
        now=NOW,
        outcome_lookup=outcome_of(criteria_met=False),
    )
    row = json.loads(verdicts.read_text(encoding="utf-8").splitlines()[0])
    row["verdict"] = RIGHT  # burying a miss (§15.4 forbids it)
    verdicts.write_text(chain.canonical_json(row) + "\n", encoding="utf-8")

    assert review.main(["--verdicts", str(verdicts), "--verify"]) == 1
    assert "BROKEN" in capsys.readouterr().err
