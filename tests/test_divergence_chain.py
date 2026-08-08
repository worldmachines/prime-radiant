"""The append-only hash chain under both ledger files (WS3, plan §8).

The chain's whole job is to make an edit *evident*. These tests are the
adversary: they append honestly, then tamper in every way a file can be
tampered with, and assert the break is found at the right line.
"""

from __future__ import annotations

import json

import pytest

from prime_radiant.divergence import chain


@pytest.fixture
def ledger(tmp_path):
    return tmp_path / "chain.jsonl"


def _append_three(path):
    return [
        chain.append_record(path, {"entry_id": f"e{i}", "payload": {"n": i}})
        for i in range(1, 4)
    ]


# --------------------------------------------------------------------------- #
# Canonical JSON                                                               #
# --------------------------------------------------------------------------- #


def test_canonical_json_is_key_order_independent():
    """Two dicts with the same content hash identically whatever the key order."""
    a = {"b": 1, "a": [3, {"z": 1, "y": 2}]}
    b = {"a": [3, {"y": 2, "z": 1}], "b": 1}
    assert chain.canonical_json(a) == chain.canonical_json(b)
    assert chain.content_hash(a) == chain.content_hash(b)


def test_content_hash_changes_with_content():
    assert chain.content_hash({"text": "a"}) != chain.content_hash({"text": "b"})


def test_canonical_json_preserves_non_ascii():
    """Non-ASCII must survive verbatim — card text is full of it."""
    assert "Tensions —" in chain.canonical_json({"t": "Tensions —"})


# --------------------------------------------------------------------------- #
# Appending                                                                    #
# --------------------------------------------------------------------------- #


def test_append_links_records_into_a_chain(ledger):
    records = _append_three(ledger)

    assert [r["seq"] for r in records] == [1, 2, 3]
    assert records[0]["prev_hash"] == chain.GENESIS_HASH
    assert records[1]["prev_hash"] == records[0]["record_hash"]
    assert records[2]["prev_hash"] == records[1]["record_hash"]


def test_append_creates_parent_directories(tmp_path):
    path = tmp_path / "deep" / "nested" / "chain.jsonl"
    chain.append_record(path, {"entry_id": "e1"})
    assert path.is_file()


def test_append_never_rewrites_prior_lines(ledger):
    chain.append_record(ledger, {"entry_id": "e1"})
    first_line = ledger.read_text(encoding="utf-8").splitlines()[0]

    chain.append_record(ledger, {"entry_id": "e2"})
    chain.append_record(ledger, {"entry_id": "e3"})

    lines = ledger.read_text(encoding="utf-8").splitlines()
    assert lines[0] == first_line, "sealing rewrote an existing line"
    assert len(lines) == 3


def test_append_strips_caller_supplied_chain_fields(ledger):
    """A payload read from elsewhere must not carry stale linkage in."""
    record = chain.append_record(
        ledger, {"entry_id": "e1", "seq": 99, "prev_hash": "beef", "record_hash": "cafe"}
    )
    assert record["seq"] == 1
    assert record["prev_hash"] == chain.GENESIS_HASH
    assert record["record_hash"] != "cafe"


def test_one_record_per_line(ledger):
    _append_three(ledger)
    lines = ledger.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3
    for line in lines:
        json.loads(line)  # each line parses standalone


def test_read_tip_of_missing_file_is_genesis(tmp_path):
    tip = chain.read_tip(tmp_path / "absent.jsonl")
    assert tip.seq == 0
    assert tip.record_hash == chain.GENESIS_HASH


def test_link_record_is_pure(ledger):
    """link_record computes; it must not touch the filesystem."""
    chain.link_record({"entry_id": "e1"}, chain.ChainTip.genesis())
    assert not ledger.exists()


# --------------------------------------------------------------------------- #
# Verification                                                                 #
# --------------------------------------------------------------------------- #


def test_verify_empty_and_missing_chains_are_ok(tmp_path):
    assert chain.verify_chain(tmp_path / "absent.jsonl").ok
    empty = tmp_path / "empty.jsonl"
    empty.write_text("", encoding="utf-8")
    report = chain.verify_chain(empty)
    assert report.ok and report.count == 0


def test_verify_intact_chain(ledger):
    _append_three(ledger)
    report = chain.verify_chain(ledger)
    assert report.ok
    assert report.count == 3
    assert report.first_bad_line is None


def test_verify_detects_edited_content(ledger):
    """Editing a field breaks that line's own record_hash."""
    _append_three(ledger)
    lines = ledger.read_text(encoding="utf-8").splitlines()
    tampered = json.loads(lines[1])
    tampered["payload"] = {"n": 999}
    lines[1] = chain.canonical_json(tampered)
    ledger.write_text("\n".join(lines) + "\n", encoding="utf-8")

    report = chain.verify_chain(ledger)
    assert not report.ok
    assert report.first_bad_line == 2
    assert "record_hash" in (report.reason or "")


def test_verify_detects_edit_to_the_final_line(ledger):
    """The last line is the one a prev_hash chain alone would miss."""
    _append_three(ledger)
    lines = ledger.read_text(encoding="utf-8").splitlines()
    tampered = json.loads(lines[-1])
    tampered["entry_id"] = "quietly-changed"
    lines[-1] = chain.canonical_json(tampered)
    ledger.write_text("\n".join(lines) + "\n", encoding="utf-8")

    report = chain.verify_chain(ledger)
    assert not report.ok
    assert report.first_bad_line == 3


def test_verify_detects_a_deleted_record(ledger):
    """Deletion leaves no trace in the line itself — seq contiguity catches it."""
    _append_three(ledger)
    lines = ledger.read_text(encoding="utf-8").splitlines()
    del lines[1]
    ledger.write_text("\n".join(lines) + "\n", encoding="utf-8")

    report = chain.verify_chain(ledger)
    assert not report.ok
    assert report.first_bad_line == 2
    assert "seq" in (report.reason or "")


def test_verify_detects_reordered_records(ledger):
    _append_three(ledger)
    lines = ledger.read_text(encoding="utf-8").splitlines()
    lines[1], lines[2] = lines[2], lines[1]
    ledger.write_text("\n".join(lines) + "\n", encoding="utf-8")

    report = chain.verify_chain(ledger)
    assert not report.ok
    assert report.first_bad_line == 2


def test_verify_detects_a_rehashed_splice(ledger):
    """Re-hashing an edited line still breaks the next record's prev_hash."""
    _append_three(ledger)
    lines = ledger.read_text(encoding="utf-8").splitlines()
    tampered = json.loads(lines[1])
    tampered["payload"] = {"n": 999}
    tampered["record_hash"] = chain.compute_record_hash(tampered)
    lines[1] = chain.canonical_json(tampered)
    ledger.write_text("\n".join(lines) + "\n", encoding="utf-8")

    report = chain.verify_chain(ledger)
    assert not report.ok
    assert report.first_bad_line == 3, "the break should surface at the next record"
    assert "prev_hash" in (report.reason or "")


def test_verify_detects_truncation_from_the_front(ledger):
    _append_three(ledger)
    lines = ledger.read_text(encoding="utf-8").splitlines()
    ledger.write_text("\n".join(lines[1:]) + "\n", encoding="utf-8")

    report = chain.verify_chain(ledger)
    assert not report.ok
    assert report.first_bad_line == 1


def test_truncation_from_the_end_stays_verifiable(ledger):
    """Dropping trailing records leaves a valid shorter chain.

    Documented, not accidental: the line-level chain cannot see records that
    were never written or were cut from the tail. That is precisely the gap the
    git commit anchors, and why the ledger is committed.
    """
    _append_three(ledger)
    lines = ledger.read_text(encoding="utf-8").splitlines()
    ledger.write_text("\n".join(lines[:2]) + "\n", encoding="utf-8")

    report = chain.verify_chain(ledger)
    assert report.ok
    assert report.count == 2


def test_verify_detects_malformed_json(ledger):
    _append_three(ledger)
    with ledger.open("a", encoding="utf-8") as handle:
        handle.write("{not json\n")
    report = chain.verify_chain(ledger)
    assert not report.ok
    assert report.first_bad_line == 4


def test_verify_detects_missing_chain_fields(ledger):
    ledger.write_text(chain.canonical_json({"entry_id": "e1"}) + "\n", encoding="utf-8")
    report = chain.verify_chain(ledger)
    assert not report.ok
    assert "missing chain fields" in (report.reason or "")


def test_appending_after_a_valid_chain_keeps_it_valid(ledger):
    _append_three(ledger)
    chain.append_record(ledger, {"entry_id": "e4"})
    assert chain.verify_chain(ledger).count == 4


def test_load_records_raises_on_malformed_json(ledger):
    ledger.write_text("{oops\n", encoding="utf-8")
    with pytest.raises(chain.ChainError):
        chain.load_records(ledger)


def test_load_records_of_missing_file_is_empty(tmp_path):
    assert chain.load_records(tmp_path / "absent.jsonl") == []
