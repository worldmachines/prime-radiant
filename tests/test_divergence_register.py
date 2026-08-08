"""Sealing into the Divergence Ledger (WS3 register half, plan §8 + §15.2).

No network: sealing is pure computation plus one appended line.
"""

from __future__ import annotations

import json
from datetime import date, datetime, timezone

import pytest

from prime_radiant.divergence import chain, register
from prime_radiant.divergence.register import (
    DEFAULT_PUBLISH_THRESHOLD,
    STATUS_PUBLISHED,
    STATUS_VAULTED,
    AlreadySealedError,
    LedgerEntry,
    RegisterError,
)

FIXED_NOW = datetime(2026, 8, 8, 12, 30, 0, tzinfo=timezone.utc)


@pytest.fixture
def registry(tmp_path):
    return tmp_path / "registry.jsonl"


def make_entry(**overrides):
    fields = {
        "entry_id": "test:entry-1",
        "text": "A conditional prophecy.",
        "review_date": "2030-01-01",
        "corpus_manifest_hash": "abc123",
        "head": "prophecy",
        "register": "seldon",
        "resolution_criteria": ["the observable crosses the threshold"],
    }
    fields.update(overrides)
    return LedgerEntry.model_validate(fields)


def triggers(*armed: bool | None):
    return [
        {"condition": f"c{i}", "kind": "rupture_signal", "currently_armed": a}
        for i, a in enumerate(armed)
    ]


# --------------------------------------------------------------------------- #
# What a seal records                                                          #
# --------------------------------------------------------------------------- #


def test_seal_writes_one_appended_line(registry):
    register.seal(make_entry(), registry_path=registry, now=FIXED_NOW)
    register.seal(
        make_entry(entry_id="test:entry-2", text="Another."),
        registry_path=registry,
        now=FIXED_NOW,
    )
    assert len(registry.read_text(encoding="utf-8").splitlines()) == 2
    assert chain.verify_chain(registry).ok


def test_sealed_record_carries_the_plan_s_fields(registry):
    record = register.seal(
        make_entry(
            grammar_id="causal_chain",
            trigger_conditions=triggers(True, False),
            tolerance_bands=[{"metric": "share", "relation": ">=", "value": 0.5}],
            window={"counterfactual_discriminator": "does the control move?"},
        ),
        registry_path=registry,
        now=FIXED_NOW,
    )

    assert record.corpus_manifest_hash == "abc123"
    assert record.head == "prophecy"
    assert record.register == "seldon"
    assert record.grammar_id == "causal_chain"
    assert record.review_date == "2030-01-01"
    assert record.tolerance_bands[0]["value"] == 0.5
    assert record.resolution_criteria == ["the observable crosses the threshold"]
    assert record.window["counterfactual_discriminator"] == "does the control move?"
    assert len(record.trigger_conditions) == 2
    assert record.sealed_at == "2026-08-08T12:30:00+00:00"


def test_content_hash_covers_text_and_sidecar(registry):
    base = register.seal(
        make_entry(sidecar={"a": 1}), registry_path=registry, now=FIXED_NOW
    )
    changed_text = register.seal(
        make_entry(entry_id="t2", text="Different prose.", sidecar={"a": 1}),
        registry_path=registry,
        now=FIXED_NOW,
    )
    changed_sidecar = register.seal(
        make_entry(entry_id="t3", sidecar={"a": 2}),
        registry_path=registry,
        now=FIXED_NOW,
    )

    assert base.content_hash != changed_text.content_hash
    assert base.content_hash != changed_sidecar.content_hash, (
        "a changed structured claim must change the content hash even when the "
        "prose is identical"
    )


def test_content_hash_is_the_canonical_json_sha256():
    entry = make_entry(sidecar={"z": 1, "a": 2})
    payload = register.build_record_payload(entry, now=FIXED_NOW)
    assert payload["content_hash"] == chain.content_hash(
        {"text": entry.text, "sidecar": entry.sidecar}
    )


# --------------------------------------------------------------------------- #
# Injectable clock                                                             #
# --------------------------------------------------------------------------- #


def test_injected_clock_sets_sealed_at():
    payload = register.build_record_payload(make_entry(), now=FIXED_NOW)
    assert payload["sealed_at"] == "2026-08-08T12:30:00+00:00"


def test_same_entry_and_clock_produce_identical_payloads():
    """Determinism: the only variable is the injected clock."""
    a = register.build_record_payload(make_entry(), now=FIXED_NOW)
    b = register.build_record_payload(make_entry(), now=FIXED_NOW)
    assert chain.canonical_json(a) == chain.canonical_json(b)


def test_clock_is_normalized_to_utc():
    from datetime import timedelta

    tz = timezone(timedelta(hours=5, minutes=30))
    payload = register.build_record_payload(
        make_entry(), now=datetime(2026, 8, 8, 18, 0, 0, tzinfo=tz)
    )
    assert payload["sealed_at"] == "2026-08-08T12:30:00+00:00"


def test_default_clock_is_used_when_none_injected(registry):
    before = datetime.now(timezone.utc)
    record = register.seal(make_entry(), registry_path=registry)
    assert datetime.fromisoformat(record.sealed_at) >= before


# --------------------------------------------------------------------------- #
# The vault rule (§15.2)                                                       #
# --------------------------------------------------------------------------- #


def test_below_threshold_is_vaulted(registry):
    record = register.seal(
        make_entry(trigger_conditions=triggers(True, False, False, False, False)),
        registry_path=registry,
        now=FIXED_NOW,
    )
    assert record.armed_fraction == 0.2
    assert record.status == STATUS_VAULTED
    assert record.vault_rule == register.VAULT_APPLIED


def test_exactly_at_threshold_is_published(registry):
    """At/above publishes — the boundary belongs to the published side."""
    record = register.seal(
        make_entry(trigger_conditions=triggers(True, True, True, True, False)),
        registry_path=registry,
        now=FIXED_NOW,
    )
    assert record.armed_fraction == 0.8 == DEFAULT_PUBLISH_THRESHOLD
    assert record.status == STATUS_PUBLISHED


def test_above_threshold_is_published(registry):
    record = register.seal(
        make_entry(trigger_conditions=triggers(True, True, True, True, True)),
        registry_path=registry,
        now=FIXED_NOW,
    )
    assert record.armed_fraction == 1.0
    assert record.status == STATUS_PUBLISHED


def test_a_vaulted_entry_is_still_sealed(registry):
    """The vault is a visibility state, not a gate on sealing (§15.2)."""
    record = register.seal(
        make_entry(trigger_conditions=triggers(False, False)),
        registry_path=registry,
        now=FIXED_NOW,
    )
    assert record.status == STATUS_VAULTED
    assert record.seq == 1
    assert registry.read_text(encoding="utf-8").strip(), "vaulted entry was not written"
    assert register.load_sealed(registry)[0].entry_id == "test:entry-1"


def test_threshold_is_overridable_per_seal(registry):
    record = register.seal(
        make_entry(trigger_conditions=triggers(True, False)),
        registry_path=registry,
        now=FIXED_NOW,
        publish_threshold=0.5,
    )
    assert record.armed_fraction == 0.5
    assert record.status == STATUS_PUBLISHED
    assert record.publish_threshold == 0.5, "the policy in force is sealed with it"


def test_unknown_arming_counts_as_not_armed():
    """WS1 briefs emit currently_armed=None; the vault must not guess upward."""
    assert register.compute_armed_fraction(triggers(True, None, None, None)) == 0.25


def test_explicit_armed_fraction_overrides_the_count():
    assert register.compute_armed_fraction(triggers(False, False), override=0.9) == 0.9


def test_conditional_entry_with_no_triggers_is_vaulted(registry):
    """A conditional prophecy naming no conditions is the §15.3 vague hedge."""
    record = register.seal(
        make_entry(shape="conditional"), registry_path=registry, now=FIXED_NOW
    )
    assert record.shape == "conditional"
    assert record.status == STATUS_VAULTED


def test_dated_entry_bypasses_the_vault_rule(registry):
    """P1–P5 and the Seldon register are dated, not conditional (§15.2)."""
    record = register.seal(make_entry(), registry_path=registry, now=FIXED_NOW)
    assert record.shape == "dated"
    assert record.armed_fraction is None, "a dated entry has no armed fraction to fake"
    assert record.status == STATUS_PUBLISHED
    assert record.vault_rule == register.VAULT_NOT_APPLICABLE_DATED


def test_shape_is_inferred_from_the_trigger_set():
    assert make_entry().effective_shape() == "dated"
    assert make_entry(trigger_conditions=triggers(True)).effective_shape() == "conditional"


def test_armed_fraction_must_be_a_fraction():
    with pytest.raises(ValueError):
        make_entry(armed_fraction=1.5)


# --------------------------------------------------------------------------- #
# Append-only discipline                                                       #
# --------------------------------------------------------------------------- #


def test_resealing_the_same_entry_id_is_refused(registry):
    register.seal(make_entry(), registry_path=registry, now=FIXED_NOW)
    with pytest.raises(AlreadySealedError, match="already sealed"):
        register.seal(
            make_entry(text="Quietly revised."), registry_path=registry, now=FIXED_NOW
        )
    assert len(registry.read_text(encoding="utf-8").splitlines()) == 1


def test_resealing_identical_content_under_a_new_id_is_refused(registry):
    register.seal(make_entry(), registry_path=registry, now=FIXED_NOW)
    with pytest.raises(AlreadySealedError, match="identical content"):
        register.seal(
            make_entry(entry_id="test:entry-2"), registry_path=registry, now=FIXED_NOW
        )


def test_allow_duplicate_permits_a_reseal(registry):
    register.seal(make_entry(), registry_path=registry, now=FIXED_NOW)
    record = register.seal(
        make_entry(), registry_path=registry, now=FIXED_NOW, allow_duplicate=True
    )
    assert record.seq == 2


def test_a_revision_is_a_new_entry_carrying_supersedes(registry):
    first = register.seal(make_entry(), registry_path=registry, now=FIXED_NOW)
    second = register.seal(
        make_entry(
            entry_id="test:entry-1-rev2",
            text="Revised prophecy.",
            supersedes="test:entry-1",
        ),
        registry_path=registry,
        now=FIXED_NOW,
    )
    records = register.load_sealed(registry)
    assert [r.entry_id for r in records] == [first.entry_id, second.entry_id]
    assert records[1].supersedes == "test:entry-1"
    assert records[0].text == "A conditional prophecy.", "the original still stands"


# --------------------------------------------------------------------------- #
# Entry validation                                                             #
# --------------------------------------------------------------------------- #


def test_review_date_accepts_a_date_object():
    assert make_entry(review_date=date(2032, 6, 1)).review_date == "2032-06-01"


def test_review_date_rejects_nonsense():
    with pytest.raises(Exception, match="ISO date"):
        make_entry(review_date="sometime next decade")


def test_a_single_criterion_string_is_listified():
    assert make_entry(resolution_criteria="only one").resolution_criteria == ["only one"]


def test_is_due_compares_against_the_review_date(registry):
    record = register.seal(
        make_entry(review_date="2030-01-01"), registry_path=registry, now=FIXED_NOW
    )
    assert not record.is_due(datetime(2029, 12, 31, tzinfo=timezone.utc))
    assert record.is_due(datetime(2030, 1, 1, tzinfo=timezone.utc))
    assert record.is_due(date(2031, 1, 1))


def test_due_entries_filters_by_date(registry):
    register.seal(
        make_entry(entry_id="a", review_date="2027-01-01", text="early"),
        registry_path=registry,
        now=FIXED_NOW,
    )
    register.seal(
        make_entry(entry_id="b", review_date="2040-01-01", text="late"),
        registry_path=registry,
        now=FIXED_NOW,
    )
    due = register.due_entries(
        register.load_sealed(registry), datetime(2030, 1, 1, tzinfo=timezone.utc)
    )
    assert [r.entry_id for r in due] == ["a"]


# --------------------------------------------------------------------------- #
# HeadResult / trace adapters                                                  #
# --------------------------------------------------------------------------- #


class FakeHeadResult:
    """Duck-typed stand-in — no trunk import, no DB, no network."""

    head = "prophecy"
    text = "The waters will retreat before the wave."
    cited_card_ids = ["machine:a", "machine:b"]
    corpus_manifest_hash = "manifest-99"
    trace_id = "trace-1"
    trace_path = "/tmp/trace-1.jsonl"
    provider = "cf_workers"
    model = "@cf/google/gemma-4-26b-a4b-it"
    context_assembler = "digest"
    sidecar = {
        "register": "delphic",
        "ontological_path": {"grammar_id": "tension_dialectic", "nodes": ["machine:a"]},
        "trigger_conditions": [{"condition": "c1", "currently_armed": True}],
        "tolerance_bands": [{"metric": "share", "value": 0.5}],
        "window": {"counterfactual_discriminator": "does the control move?"},
        "probability": 0.4,
    }


def test_from_head_result_lifts_sidecar_and_metadata():
    entry = register.from_head_result(
        FakeHeadResult(), entry_id="p:1", review_date="2030-01-01"
    )
    assert entry.head == "prophecy"
    assert entry.register == "delphic"
    assert entry.grammar_id == "tension_dialectic"
    assert entry.corpus_manifest_hash == "manifest-99"
    assert entry.cited_card_ids == ["machine:a", "machine:b"]
    assert entry.probability == 0.4
    assert entry.effective_shape() == "conditional"
    assert entry.source["trace_id"] == "trace-1"


def test_head_result_with_full_trigger_set_publishes(registry):
    record = register.seal(
        register.from_head_result(
            FakeHeadResult(), entry_id="p:1", review_date="2030-01-01"
        ),
        registry_path=registry,
        now=FIXED_NOW,
    )
    assert record.armed_fraction == 1.0
    assert record.status == STATUS_PUBLISHED
    assert record.window["counterfactual_discriminator"] == "does the control move?"


def _write_trace(path):
    rows = [
        {
            "record": "meta",
            "trace_id": "abc",
            "head": "query",
            "question": "why?",
            "provider": "cf_workers",
            "model": "gemma",
            "corpus_manifest_hash": "manifest-7",
            "context_assembler": "digest",
        },
        {"record": "assistant", "turn": 1, "content": "thinking"},
        {
            "record": "final",
            "text": "Because the coupling held.",
            "cited_card_ids": ["machine:venice-1450"],
        },
    ]
    path.write_text(
        "\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8"
    )
    return path


def test_entry_from_trace_reads_meta_and_final(tmp_path):
    trace = _write_trace(tmp_path / "trace.jsonl")
    entry = register.entry_from_trace(
        trace, entry_id="q:1", review_date="2030-01-01", kind="prediction"
    )
    assert entry.text == "Because the coupling held."
    assert entry.head == "query"
    assert entry.corpus_manifest_hash == "manifest-7"
    assert entry.cited_card_ids == ["machine:venice-1450"]
    assert entry.source["trace_path"] == str(trace)


def test_entry_from_trace_rejects_an_incomplete_trace(tmp_path):
    partial = tmp_path / "partial.jsonl"
    partial.write_text(json.dumps({"record": "meta", "head": "query"}) + "\n", "utf-8")
    with pytest.raises(RegisterError, match="missing a 'meta' and/or 'final'"):
        register.entry_from_trace(partial, entry_id="q:1", review_date="2030-01-01")


def test_entry_from_trace_rejects_a_missing_file(tmp_path):
    with pytest.raises(RegisterError, match="trace not found"):
        register.entry_from_trace(
            tmp_path / "nope.jsonl", entry_id="q:1", review_date="2030-01-01"
        )


# --------------------------------------------------------------------------- #
# CLI                                                                          #
# --------------------------------------------------------------------------- #


def test_cli_seals_from_a_trace(tmp_path, registry, capsys):
    trace = _write_trace(tmp_path / "trace.jsonl")
    code = register.main(
        [
            "--trace", str(trace),
            "--entry-id", "q:1",
            "--review-date", "2030-01-01",
            "--registry", str(registry),
            "--now", "2026-08-08T12:30:00+00:00",
            "--criterion", "the coupling is still recorded",
        ]
    )
    assert code == 0
    assert "sealed seq=1" in capsys.readouterr().out
    sealed = register.load_sealed(registry)
    assert sealed[0].entry_id == "q:1"
    assert sealed[0].resolution_criteria == ["the coupling is still recorded"]


def test_cli_dry_run_writes_nothing(tmp_path, registry, capsys):
    trace = _write_trace(tmp_path / "trace.jsonl")
    code = register.main(
        [
            "--trace", str(trace),
            "--entry-id", "q:1",
            "--review-date", "2030-01-01",
            "--registry", str(registry),
            "--dry-run",
        ]
    )
    assert code == 0
    assert not registry.exists()
    assert json.loads(capsys.readouterr().out)["entry_id"] == "q:1"


def test_cli_parses_a_json_trigger_set(tmp_path, registry):
    trace = _write_trace(tmp_path / "trace.jsonl")
    register.main(
        [
            "--trace", str(trace),
            "--entry-id", "q:1",
            "--review-date", "2030-01-01",
            "--registry", str(registry),
            "--triggers", json.dumps([{"condition": "c1", "currently_armed": True}]),
        ]
    )
    record = register.load_sealed(registry)[0]
    assert record.armed_fraction == 1.0
    assert record.shape == "conditional"


def test_cli_verify_reports_an_intact_chain(registry, capsys):
    register.seal(make_entry(), registry_path=registry, now=FIXED_NOW)
    assert register.main(["--registry", str(registry), "--verify"]) == 0
    assert "chain intact" in capsys.readouterr().out


def test_cli_verify_reports_a_broken_chain(registry, capsys):
    register.seal(make_entry(), registry_path=registry, now=FIXED_NOW)
    line = json.loads(registry.read_text(encoding="utf-8").splitlines()[0])
    line["text"] = "tampered"
    registry.write_text(chain.canonical_json(line) + "\n", encoding="utf-8")

    assert register.main(["--registry", str(registry), "--verify"]) == 1
    assert "BROKEN" in capsys.readouterr().err


def test_cli_refuses_a_duplicate_with_exit_code_2(tmp_path, registry, capsys):
    trace = _write_trace(tmp_path / "trace.jsonl")
    args = [
        "--trace", str(trace),
        "--entry-id", "q:1",
        "--review-date", "2030-01-01",
        "--registry", str(registry),
    ]
    assert register.main(args) == 0
    assert register.main(args) == 2
    assert "refused" in capsys.readouterr().err


def test_cli_lists_sealed_entries(registry, capsys):
    register.seal(make_entry(), registry_path=registry, now=FIXED_NOW)
    assert register.main(["--registry", str(registry), "--list"]) == 0
    out = capsys.readouterr().out
    assert "test:entry-1" in out and "published" in out


def test_cli_requires_a_review_date(tmp_path, registry):
    trace = _write_trace(tmp_path / "trace.jsonl")
    with pytest.raises(SystemExit):
        register.main(
            ["--trace", str(trace), "--entry-id", "q:1", "--registry", str(registry)]
        )
