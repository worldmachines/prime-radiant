"""Tests for scripts/augment_tensions.py.

Covers: heading detection, response validation/parsing, the byte-preserving
splice (both the folded-block-scalar case and the quoted-scalar fallback
case) with a Pydantic round-trip, and end-to-end `augment_card` / `run`
behavior (written / skipped-has-heading / dry-run / retry-then-succeed /
validation-fail / model-error / parse-fail / schema-invalid / idempotent
resume / --limit) — all against a fake model client. No live network calls;
there is no `.env` in this worktree.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import augment_tensions as at  # noqa: E402
from prime_radiant import Machine, MachineCardWarning  # noqa: E402
from prime_radiant.cf_workers import CFAPIError  # noqa: E402


# --------------------------------------------------------------------------- #
# Fixture card builders                                                       #
# --------------------------------------------------------------------------- #

_REQUIRED_FIELDS_YAML = """lifecycle_status: proposed
class_card: true
wave_source: test
canon_flag: "[CANON]"
sources:
  - author: Test Author
    work: Test Work
is_place: false
is_path: false
machine_type: corporeal
substrate:
  - social
plasticity: rigid
has_interiority: true
actant_type: organization
parent_machine: MM
phase_in_parent: day
world_machine_phase: day
pace_layer: commerce
regime: complicated
machine_lifespan: 250
motor: pull
t_active_start: 1500
inputs:
  - name: in
    flow_type: matter
    canon_flag: "[CANON]"
    sources:
      - author: Test Author
        work: Test Work
outputs:
  - name: out
    flow_type: matter
    canon_flag: "[CANON]"
    sources:
      - author: Test Author
        work: Test Work
state_variables:
  - name: regime
    value: chaotic
    canon_flag: "[CANON]"
    sources:
      - author: Test Author
        work: Test Work
    wave_source: wave-test
"""


def folded_card_yaml(card_id: str = "machine:test-folded", extra_paragraph: str = "") -> str:
    """A minimal, schema-valid card whose ``description`` uses the corpus's
    dominant style: a folded block scalar (``>-``), 2-space indented — the
    style used by 240 of the 255 real cards."""
    tail = ("\n\n  " + extra_paragraph) if extra_paragraph else ""
    return (
        f"id: {card_id}\n"
        "name: Test Folded Card\n"
        "description: >-\n"
        "  First paragraph of the description, folded style, spans\n"
        f"  multiple source lines.{tail}\n"
        + _REQUIRED_FIELDS_YAML
    )


def quoted_card_yaml(card_id: str = "machine:test-quoted") -> str:
    """A minimal, schema-valid card whose ``description`` uses the rarer
    single-quoted multi-line style (15 of 255 real cards) — exercises the
    splice fallback path."""
    return (
        f"id: {card_id}\n"
        "name: Test Quoted Card\n"
        "description: 'Class card for a quoted-style description. Fox''s Journal is\n"
        "  cited here to exercise escaped single quotes across a line break.'\n"
        + _REQUIRED_FIELDS_YAML
    )


VALID_RESPONSE = """## Tensions
- kind: zombie_load_bearing
  counterparty: machine:some-target
  claim: The shell outlived the function it once performed.
  rupture_signal: A formal discontinuation of the legacy charter.
  phase: resolved
- kind: coupling_divergence
  counterparty: machine:other-target
  claim: The coupling's founding premise no longer matches current behavior.
  rupture_signal: A successor still citing the original charter language.
  phase: loading
"""


def _load(text: str) -> dict:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MachineCardWarning)
        return yaml.safe_load(text)


def _validate(d: dict) -> Machine:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MachineCardWarning)
        return Machine(**d)


# Sanity: the fixtures themselves round-trip before any test touches them.
def test_fixtures_are_valid_cards():
    _validate(_load(folded_card_yaml()))
    _validate(_load(quoted_card_yaml()))


# --------------------------------------------------------------------------- #
# has_tensions_heading                                                        #
# --------------------------------------------------------------------------- #


class TestHasTensionsHeading:
    def test_absent(self):
        assert not at.has_tensions_heading("Just a plain description.")

    def test_absent_empty(self):
        assert not at.has_tensions_heading("")
        assert not at.has_tensions_heading(None)  # type: ignore[arg-type]

    def test_present(self):
        assert at.has_tensions_heading("Some prose.\n\n## Tensions\n- kind: x")

    def test_present_case_insensitive_and_spacing(self):
        assert at.has_tensions_heading("prose\n\n##   tensions\nmore")
        assert at.has_tensions_heading("prose\n\n##TENSIONS\nmore")

    def test_heading_substring_in_prose_does_not_false_positive_oddly(self):
        # '## Tensions' really is the marker; unrelated headings don't match.
        assert not at.has_tensions_heading("## Tension in the market\nprose")


# --------------------------------------------------------------------------- #
# validate_tensions_response                                                  #
# --------------------------------------------------------------------------- #


class TestValidateTensionsResponse:
    def test_valid_two_items(self):
        result = at.validate_tensions_response(VALID_RESPONSE)
        assert result.ok
        assert result.item_count == 2
        assert result.error is None

    def test_empty(self):
        result = at.validate_tensions_response("")
        assert not result.ok
        assert "empty" in result.error

    def test_whitespace_only(self):
        result = at.validate_tensions_response("   \n  \n")
        assert not result.ok

    def test_missing_heading(self):
        text = (
            "- kind: zombie_load_bearing\n"
            "  claim: something\n"
        )
        result = at.validate_tensions_response(text)
        assert not result.ok
        assert "heading" in result.error

    def test_heading_but_no_kind(self):
        text = "## Tensions\nThere are some tensions but no items listed."
        result = at.validate_tensions_response(text)
        assert not result.ok
        assert "kind" in result.error

    def test_kind_outside_enum_is_not_matched(self):
        text = "## Tensions\n- kind: made_up_kind\n  claim: something\n"
        result = at.validate_tensions_response(text)
        assert not result.ok

    def test_valid_kind_but_no_claim(self):
        text = "## Tensions\n- kind: legitimacy_debt\n  counterparty: x\n  phase: latent\n"
        result = at.validate_tensions_response(text)
        assert not result.ok
        assert "claim" in result.error

    def test_one_good_item_among_bad_ones_is_enough(self):
        text = (
            "## Tensions\n"
            "- kind: heretic_incubation\n"
            "  claim: \n"  # empty claim
            "- kind: coupling_divergence\n"
            "  claim: a real one-sentence claim\n"
        )
        result = at.validate_tensions_response(text)
        assert result.ok
        assert result.item_count == 1

    def test_all_five_kinds_are_accepted(self):
        for kind in at.TENSION_KINDS:
            text = f"## Tensions\n- kind: {kind}\n  claim: a claim\n"
            result = at.validate_tensions_response(text)
            assert result.ok, f"kind {kind} should validate"


# --------------------------------------------------------------------------- #
# _normalize_tensions_block                                                   #
# --------------------------------------------------------------------------- #


class TestNormalizeTensionsBlock:
    def test_strips_preamble(self):
        raw = "Sure, here is the section:\n\n## Tensions\n- kind: legitimacy_debt\n  claim: x\n"
        normalized = at._normalize_tensions_block(raw)
        assert normalized.startswith("## Tensions")

    def test_normalizes_heading_spelling(self):
        raw = "##   tensions\n- kind: legitimacy_debt\n  claim: x"
        normalized = at._normalize_tensions_block(raw)
        assert normalized.startswith("## Tensions")

    def test_strips_trailing_blank_lines(self):
        raw = "## Tensions\n- kind: legitimacy_debt\n  claim: x\n\n\n   \n"
        normalized = at._normalize_tensions_block(raw)
        assert normalized.endswith("claim: x")
        assert "\n\n" not in normalized[-5:]


# --------------------------------------------------------------------------- #
# splice_tensions_into_description — byte preservation + round-trip           #
# --------------------------------------------------------------------------- #


class TestSpliceTensionsIntoDescription:
    def test_folded_case_preserves_every_original_line(self):
        raw = folded_card_yaml()
        original = _load(raw)["description"]
        block = at._normalize_tensions_block(VALID_RESPONSE)

        new_raw = at.splice_tensions_into_description(raw, block, original)

        orig_lines = raw.split("\n")
        new_lines = new_raw.split("\n")
        # Every original line still appears, in order, as a prefix of the
        # new file (only new lines are inserted, nothing is rewritten).
        assert new_lines[: len(orig_lines) - 1] == orig_lines[:-1] or _is_prefix_with_insertion(
            orig_lines, new_lines
        )

    def test_folded_case_round_trips_and_preserves_content(self):
        raw = folded_card_yaml()
        original = _load(raw)["description"]
        block = at._normalize_tensions_block(VALID_RESPONSE)

        new_raw = at.splice_tensions_into_description(raw, block, original)
        new_dict = _load(new_raw)
        m = _validate(new_dict)

        assert m.id == "machine:test-folded"
        assert new_dict["description"].startswith(original.rstrip("\n"))
        assert at.has_tensions_heading(new_dict["description"])
        assert "zombie_load_bearing" in new_dict["description"]

    def test_quoted_fallback_round_trips_and_preserves_content(self):
        raw = quoted_card_yaml()
        original = _load(raw)["description"]
        block = at._normalize_tensions_block(VALID_RESPONSE)

        new_raw = at.splice_tensions_into_description(raw, block, original)
        new_dict = _load(new_raw)
        m = _validate(new_dict)

        assert m.id == "machine:test-quoted"
        # Original prose (including the escaped apostrophe) survives intact.
        assert "Fox's Journal is" in new_dict["description"]
        assert new_dict["description"].startswith(original.rstrip("\n"))
        assert at.has_tensions_heading(new_dict["description"])

    def test_quoted_fallback_leaves_other_fields_untouched(self):
        raw = quoted_card_yaml()
        original = _load(raw)["description"]
        block = at._normalize_tensions_block(VALID_RESPONSE)
        new_raw = at.splice_tensions_into_description(raw, block, original)

        orig_lines = raw.split("\n")
        new_lines = new_raw.split("\n")
        # Everything from "lifecycle_status:" onward (the fields after
        # description) is byte-identical, in the same relative order, at
        # the tail of both files.
        tail_start = next(i for i, ln in enumerate(orig_lines) if ln.startswith("lifecycle_status:"))
        orig_tail = orig_lines[tail_start:]
        new_tail_start = next(i for i, ln in enumerate(new_lines) if ln.startswith("lifecycle_status:"))
        assert new_lines[new_tail_start:] == orig_tail

    def test_no_description_field_raises(self):
        with pytest.raises(ValueError):
            at.splice_tensions_into_description("id: x\nname: y\n", "## Tensions\n- kind: x", "")


def _is_prefix_with_insertion(orig_lines: list[str], new_lines: list[str]) -> bool:
    """True if new_lines equals orig_lines with extra lines inserted
    somewhere (i.e. every original line is still present, in order)."""
    it = iter(new_lines)
    for ol in orig_lines:
        for nl in it:
            if nl == ol:
                break
        else:
            return False
    return True


# --------------------------------------------------------------------------- #
# Fake model client                                                           #
# --------------------------------------------------------------------------- #


class FakeModelClient:
    """Injectable stand-in for the ``model_call`` seam. Queue up canned
    responses (or exceptions) per call; records every call's args."""

    def __init__(self, responses: list[str | Exception]):
        self._responses = list(responses)
        self.calls: list[tuple[str, str, str | None]] = []

    def __call__(self, card_id: str, prompt: str, *, retry_note: str | None = None) -> str:
        self.calls.append((card_id, prompt, retry_note))
        if not self._responses:
            raise AssertionError("FakeModelClient exhausted — unexpected extra call")
        item = self._responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


# --------------------------------------------------------------------------- #
# augment_card — end to end against a fake client                            #
# --------------------------------------------------------------------------- #


class TestAugmentCard:
    def test_written_on_first_valid_response(self, tmp_path: Path):
        p = tmp_path / "test-folded.yaml"
        p.write_text(folded_card_yaml(), encoding="utf-8")
        client = FakeModelClient([VALID_RESPONSE])

        outcome = at.augment_card(p, model_call=client)

        assert outcome.status == "written"
        assert len(client.calls) == 1
        assert client.calls[0][2] is None  # no retry_note on first attempt
        on_disk = _load(p.read_text(encoding="utf-8"))
        assert at.has_tensions_heading(on_disk["description"])
        _validate(on_disk)  # still schema-valid

    def test_skipped_when_heading_already_present(self, tmp_path: Path):
        raw = folded_card_yaml(extra_paragraph="## Tensions\n  - kind: legitimacy_debt\n    claim: already here")
        p = tmp_path / "test-has-heading.yaml"
        p.write_text(raw, encoding="utf-8")
        client = FakeModelClient([VALID_RESPONSE])  # should never be consumed

        outcome = at.augment_card(p, model_call=client)

        assert outcome.status == "skipped-has-heading"
        assert client.calls == []
        assert p.read_text(encoding="utf-8") == raw  # untouched, byte for byte

    def test_dry_run_writes_nothing(self, tmp_path: Path):
        raw = folded_card_yaml()
        p = tmp_path / "test-dry.yaml"
        p.write_text(raw, encoding="utf-8")
        client = FakeModelClient([VALID_RESPONSE])

        outcome = at.augment_card(p, model_call=client, dry_run=True)

        assert outcome.status == "dry-run"
        assert p.read_text(encoding="utf-8") == raw  # untouched

    def test_retry_once_on_invalid_then_succeeds(self, tmp_path: Path):
        p = tmp_path / "test-retry.yaml"
        p.write_text(folded_card_yaml(), encoding="utf-8")
        client = FakeModelClient(["not a tensions section at all", VALID_RESPONSE])

        outcome = at.augment_card(p, model_call=client)

        assert outcome.status == "written"
        assert len(client.calls) == 2
        assert client.calls[0][2] is None
        assert client.calls[1][2] is not None  # retry_note carries the validation error
        assert "heading" in client.calls[1][2]

    def test_validation_fail_after_one_retry_writes_nothing(self, tmp_path: Path):
        raw = folded_card_yaml()
        p = tmp_path / "test-badtwice.yaml"
        p.write_text(raw, encoding="utf-8")
        client = FakeModelClient(["garbage one", "garbage two"])

        outcome = at.augment_card(p, model_call=client)

        assert outcome.status == "skip-validation-fail"
        assert len(client.calls) == 2
        assert p.read_text(encoding="utf-8") == raw

    def test_model_error_skips_without_writing(self, tmp_path: Path):
        raw = folded_card_yaml()
        p = tmp_path / "test-modelerror.yaml"
        p.write_text(raw, encoding="utf-8")
        client = FakeModelClient([CFAPIError("CF 400: bad request")])

        outcome = at.augment_card(p, model_call=client)

        assert outcome.status == "skip-model-error"
        assert p.read_text(encoding="utf-8") == raw

    def test_parse_fail_on_broken_yaml(self, tmp_path: Path):
        p = tmp_path / "test-broken.yaml"
        p.write_text("id: [this is not\nvalid: yaml: at all:\n", encoding="utf-8")
        client = FakeModelClient([VALID_RESPONSE])

        outcome = at.augment_card(p, model_call=client)

        assert outcome.status == "skip-parse-fail"
        assert client.calls == []

    def test_schema_invalid_result_skips_without_writing(self, tmp_path: Path):
        # A card that's already missing a required field (machine_type, no
        # default in the schema) — the splice succeeds textually, but the
        # Pydantic round-trip must still fail, and the file must be left
        # untouched.
        raw = folded_card_yaml().replace("machine_type: corporeal\n", "")
        p = tmp_path / "test-invalid-card.yaml"
        p.write_text(raw, encoding="utf-8")
        client = FakeModelClient([VALID_RESPONSE])

        outcome = at.augment_card(p, model_call=client)

        assert outcome.status == "skip-schema-invalid"
        assert p.read_text(encoding="utf-8") == raw


# --------------------------------------------------------------------------- #
# run() — batch loop: idempotent resume + --limit semantics                   #
# --------------------------------------------------------------------------- #


class TestRun:
    def test_idempotent_resume(self, tmp_path: Path):
        (tmp_path / "a.yaml").write_text(folded_card_yaml("machine:a"), encoding="utf-8")
        (tmp_path / "b.yaml").write_text(folded_card_yaml("machine:b"), encoding="utf-8")

        client = FakeModelClient([VALID_RESPONSE, VALID_RESPONSE])
        outcomes = at.run(tmp_path, model_call=client)
        statuses = {o.card_id: o.status for o in outcomes}
        assert statuses == {"machine:a": "written", "machine:b": "written"}

        # Second pass: both already carry the heading now — no model calls.
        client2 = FakeModelClient([])
        outcomes2 = at.run(tmp_path, model_call=client2)
        statuses2 = {o.card_id: o.status for o in outcomes2}
        assert statuses2 == {
            "machine:a": "skipped-has-heading",
            "machine:b": "skipped-has-heading",
        }
        assert client2.calls == []

    def test_limit_stops_after_n_processed_cards(self, tmp_path: Path):
        already = folded_card_yaml(
            "machine:already", extra_paragraph="## Tensions\n  - kind: legitimacy_debt\n    claim: x"
        )
        (tmp_path / "0-already.yaml").write_text(already, encoding="utf-8")
        (tmp_path / "1-needs.yaml").write_text(folded_card_yaml("machine:needs-1"), encoding="utf-8")
        (tmp_path / "2-needs.yaml").write_text(folded_card_yaml("machine:needs-2"), encoding="utf-8")

        client = FakeModelClient([VALID_RESPONSE])  # only enough for ONE augmentation
        outcomes = at.run(tmp_path, model_call=client, limit=1)

        card_ids = [o.card_id for o in outcomes]
        assert card_ids == ["machine:already", "machine:needs-1"]
        assert (tmp_path / "2-needs.yaml").read_text(encoding="utf-8") == folded_card_yaml(
            "machine:needs-2"
        )

    def test_dry_run_leaves_directory_untouched(self, tmp_path: Path):
        raw_a = folded_card_yaml("machine:a")
        raw_b = folded_card_yaml("machine:b")
        (tmp_path / "a.yaml").write_text(raw_a, encoding="utf-8")
        (tmp_path / "b.yaml").write_text(raw_b, encoding="utf-8")

        client = FakeModelClient([VALID_RESPONSE, VALID_RESPONSE])
        outcomes = at.run(tmp_path, model_call=client, dry_run=True)

        assert {o.status for o in outcomes} == {"dry-run"}
        assert (tmp_path / "a.yaml").read_text(encoding="utf-8") == raw_a
        assert (tmp_path / "b.yaml").read_text(encoding="utf-8") == raw_b


# --------------------------------------------------------------------------- #
# build_prompt                                                                #
# --------------------------------------------------------------------------- #


class TestBuildPrompt:
    def test_contains_card_id_and_format_spec_and_card_text(self):
        prompt = at.build_prompt("machine:foo", "id: machine:foo\nname: Foo\n")
        assert "machine:foo" in prompt
        assert "## Tensions" in prompt
        assert "id: machine:foo" in prompt
        for kind in at.TENSION_KINDS:
            assert kind in prompt
