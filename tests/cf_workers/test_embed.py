"""Integration test against the real CF Workers AI embedding endpoint.

Skipped when ``CLOUDFLARE_ACCOUNT_ID`` / ``CLOUDFLARE_API_TOKEN`` are unset
so unit-test runs in dev / CI don't make network calls or require secrets.
"""

from __future__ import annotations

import os

import pytest

from prime_radiant.cf_workers import EXPECTED_EMBED_DIM, embed_batch


# ``live`` exempts this file from the suite-wide no-network guard in
# tests/conftest.py — it is one of the two tests that is *supposed* to go out.
pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(
        not (
            os.environ.get("CLOUDFLARE_ACCOUNT_ID")
            and (os.environ.get("CF_AI_TOKEN") or os.environ.get("CLOUDFLARE_API_TOKEN"))
        ),
        reason="CF credentials not configured",
    ),
]


def test_embed_three_short_strings() -> None:
    texts = [
        "Venice 1500 maritime trade",
        "Joint-stock company, 1602",
        "Federal Reserve System",
    ]
    vectors = embed_batch(texts, batch_size=3)
    assert len(vectors) == 3
    for v in vectors:
        assert len(v) == EXPECTED_EMBED_DIM
        assert all(isinstance(x, float) for x in v)
        # Trivial sanity: not the zero vector.
        assert any(abs(x) > 1e-9 for x in v)
