"""Offline fixtures for the WS2 salience tests.

Every test in this package runs without a socket. The harvester takes a
transport, so :class:`FakeTransport` replaces it with a lookup over recorded
response bodies — which also makes each test's *request* assertable, not just
its result.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

import pytest

from prime_radiant.salience.harvest import Response, TransportError

FIXTURE_DIR = Path(__file__).parent / "fixtures"


class FakeTransport:
    """A transport that answers from a dict and records every call.

    ``routes`` maps a substring of the URL to either a :class:`Response`, a
    callable taking the URL, or an exception instance to raise. The first
    matching substring wins; anything unmatched is a 404, which is what the
    live API returns for an unknown article.
    """

    def __init__(self, routes: Mapping[str, Any] | None = None) -> None:
        self.routes = dict(routes or {})
        self.calls: list[str] = []
        self.headers: list[dict[str, str]] = []

    def get(self, url: str, *, headers: Mapping[str, str], timeout: float) -> Response:
        self.calls.append(url)
        self.headers.append(dict(headers or {}))
        for key, value in self.routes.items():
            if key in url:
                if isinstance(value, BaseException):
                    raise value
                if callable(value):
                    return value(url)
                return value
        return Response(404, json.dumps({"title": "Not found."}), url)


def pageviews_body(
    article: str,
    points: Mapping[str, float],
    *,
    project: str = "en.wikipedia",
) -> str:
    """Build a Wikimedia per-article response body from ``{'YYYY-MM': views}``."""
    items = [
        {
            "project": project,
            "article": article,
            "granularity": "monthly",
            "timestamp": f"{period.replace('-', '')}0100",
            "access": "all-access",
            "agent": "user",
            "views": views,
        }
        for period, views in sorted(points.items())
    ]
    return json.dumps({"items": items})


def ok(article: str, points: Mapping[str, float]) -> Response:
    return Response(200, pageviews_body(article, points), f"https://x/{article}")


@pytest.fixture
def fixture_dir() -> Path:
    return FIXTURE_DIR


@pytest.fixture
def recorded_pageviews() -> dict[str, Any]:
    """A real (trimmed) API response, recorded from the live harvest."""
    path = FIXTURE_DIR / "wikipedia_pageviews_chatgpt.json"
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def cards() -> list[dict[str, Any]]:
    """Card rows shaped like the ``cards`` KG table, covering every term rule."""
    return [
        {
            "id": "machine:chatgpt-instance-2022",
            "name": "ChatGPT (OpenAI Conversational AI Product, 2022)",
            "t_active_start": 2022,
            "t_active_end": None,
            "payload": json.dumps({"notable_instances": None}),
        },
        {
            "id": "machine:bytedance-tiktok-algorithm-2012",
            "name": "ByteDance / TikTok Algorithm (2012)",
            "t_active_start": 2012,
            "t_active_end": None,
            "payload": json.dumps(
                {
                    "notable_instances": [
                        {"name": "Douyin (抖音, September 2016)"},
                        {"name": "CapCut (video editor, 2020+)"},
                    ]
                }
            ),
        },
        {
            "id": "machine:amsterdam-bourse-1602",
            "name": "Amsterdam Bourse (1602) — World's First Formal Stock Exchange",
            "t_active_start": 1602,
            "t_active_end": 1795,
            "payload": json.dumps(
                {
                    "notable_instances": [
                        {"name": "Beurs van Hendrick de Keyser building (1611)"}
                    ]
                }
            ),
        },
    ]


@pytest.fixture
def params() -> dict[str, Any]:
    """Params shaped like ``conf/base/parameters_salience.yml``, but offline."""
    return {
        "terms": {"max_terms": 8, "max_title_attempts": 3},
        "harvest": {
            "mode": "live",
            "max_requests": 10,
            "max_cards": 5,
            "prefer": "recent_active",
        },
        "sources": {
            "wikipedia_pageviews": {
                "enabled": True,
                "start": "2015-07",
                "end": "2016-06",
                "max_titles": 3,
            },
            "books_ngrams": {"enabled": False},
            "gdelt": {"enabled": False},
            "chronicling_america": {"enabled": False},
        },
        "normalize": {"min_points": 2},
        "report": {"top_movers": 5},
    }


__all__ = ["FakeTransport", "TransportError", "ok", "pageviews_body"]
