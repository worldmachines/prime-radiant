"""SourceCitation provenance fields: round-trip, validators, defaults."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from prime_radiant import SourceCitation

SHA = "a" * 64


def test_legacy_citation_still_valid():
    c = SourceCitation(author="Braudel, Fernand", work="Civilization and Capitalism", year=1979)
    assert c.url is None and c.oldid is None and c.snapshot_sha256 is None
    assert c.model_dump(exclude_unset=True) == {
        "author": "Braudel, Fernand", "work": "Civilization and Capitalism", "year": 1979}


def test_full_provenance_round_trip():
    raw = {
        "author": "Wikipedia contributors", "work": "Qanat",
        "url": "https://en.wikipedia.org/wiki/Qanat", "oldid": 1291847362,
        "retrieved": "2026-08-27",
        "quoted_span": "Gonabad qanats were built 700 BCE to 500 BCE",
        "snapshot_sha256": SHA, "archive_url": "https://web.archive.org/web/2026/https://en.wikipedia.org/wiki/Qanat",
    }
    c = SourceCitation(**raw)
    assert c.retrieved == date(2026, 8, 27)
    dumped = c.model_dump(mode="json", exclude_unset=True)
    assert dumped == raw            # ISO date string survives the JSON-mode dump
    assert SourceCitation(**dumped) == c


def test_retrieved_accepts_yaml_date_object():
    c = SourceCitation(author="A", work="B", retrieved=date(2026, 9, 8))
    assert c.retrieved.isoformat() == "2026-09-08"


def test_quoted_span_requires_snapshot():
    with pytest.raises(ValidationError, match="quoted_span requires snapshot_sha256"):
        SourceCitation(author="A", work="B", quoted_span="some text")
    ok = SourceCitation(author="A", work="B", quoted_span="some text", snapshot_sha256=SHA)
    assert ok.quoted_span == "some text"


def test_blank_quoted_span_rejected():
    with pytest.raises(ValidationError, match="blank"):
        SourceCitation(author="A", work="B", quoted_span="   ", snapshot_sha256=SHA)


@pytest.mark.parametrize("bad", ["abc", "A" * 63, "g" * 64, "0x" + "a" * 62])
def test_snapshot_sha256_must_be_64_hex(bad):
    with pytest.raises(ValidationError):
        SourceCitation(author="A", work="B", snapshot_sha256=bad)


def test_snapshot_sha256_lowercased():
    c = SourceCitation(author="A", work="B", snapshot_sha256="A" * 64)
    assert c.snapshot_sha256 == "a" * 64


@pytest.mark.parametrize("given", [
    "10.1038/s41586-020-2649-2",
    "https://doi.org/10.1038/s41586-020-2649-2",
    "doi:10.1038/s41586-020-2649-2",
    "http://dx.doi.org/10.1038/s41586-020-2649-2",
])
def test_doi_normalised_to_bare(given):
    assert SourceCitation(author="A", work="B", doi=given).doi == "10.1038/s41586-020-2649-2"


def test_doi_must_look_like_doi():
    with pytest.raises(ValidationError, match="must start with '10.'"):
        SourceCitation(author="A", work="B", doi="not-a-doi")


def test_oldid_positive():
    with pytest.raises(ValidationError):
        SourceCitation(author="A", work="B", oldid=0)


def test_extra_fields_still_forbidden():
    with pytest.raises(ValidationError):
        SourceCitation(author="A", work="B", revision=12)
