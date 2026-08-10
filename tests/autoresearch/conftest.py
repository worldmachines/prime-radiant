"""Fixtures for the WS5 tournament harness tests.

Everything here is offline. The two expensive seams — the trunk's ``ask()``
and the Opus judge — are replaced by fakes that record their calls, so the
tests can assert on *how many* live calls a round would have made, which is
the property the budgets and the cache exist to control.
"""

from __future__ import annotations

import dataclasses
import json
from types import SimpleNamespace
from typing import Any

import pytest

from prime_radiant.trunk import heads as trunk_heads

REPO_ROOT_MARKER = "phase-4-TODO-reasoning"


#: Heads pinned *unbuilt* for the harness tests. These tests assert on skip
#: counts, budget spend and league-table shape, all of which move when a head
#: lands — prophecy landing broke 11 of them, prediction would have broken the
#: same ones again. The list is the registry these tests were written against,
#: not a claim about what is built: add a head here when it lands, and the
#: harness tests keep testing the harness.
_PINNED_UNBUILT: tuple[str, ...] = ("prophecy", "prediction")


@pytest.fixture(autouse=True)
def _pin_head_registry(monkeypatch):
    """Pin the head registry these tests were written against.

    The harness reads the *live* registry on every call — that is the design
    (``runner.head_availability``), and it is why the same slate runs more of
    itself as heads land. It also means a harness test that counts skips is
    really counting today's registry unless something pins it. This does.

    The landed-head tests re-patch one head *built* on top of this, which is
    the honest way round: the default is a known registry, and a test that
    cares about a head landing says so.
    """
    for name in _PINNED_UNBUILT:
        spec = trunk_heads.HEADS.get(name)
        if spec is None or not spec.implemented:
            continue
        monkeypatch.setitem(
            trunk_heads.HEADS,
            name,
            dataclasses.replace(
                spec,
                missing_dependency="pinned unbuilt by tests/autoresearch/conftest.py",
                prompt_fn=None,
                context_assembler_fn=None,
                hindcast_default=False,
            ),
        )


@pytest.fixture
def isolated_root(tmp_path, monkeypatch):
    """Point the trunk's ``project_root()`` at an empty temp dir.

    Keeps the harness hermetic: no repo digest artefact, no ``conf/``, so the
    reasoning config falls back to its documented defaults and the corpus stamp
    is computed from the fixture cards rather than from the real corpus.
    """
    monkeypatch.setenv("PRIME_RADIANT_ROOT", str(tmp_path))
    return tmp_path


@pytest.fixture
def cards() -> list[dict[str, Any]]:
    """A miniature corpus straddling a 1963 pivot."""

    def card(
        card_id: str,
        name: str,
        start: int,
        end: int | None,
        era: str,
        currency: float,
    ) -> dict[str, Any]:
        return {
            "id": card_id,
            "name": name,
            "description": f"{name} — a machine for testing.",
            "parent_machine": era,
            "phase_in_parent": "operational",
            "t_active_start": start,
            "t_active_end": end,
            "currency_index": currency,
            "payload": json.dumps({"id": card_id, "name": name}),
        }

    return [
        card("machine:telephone-network", "telephone network", 1876, None, "DM", 0.9),
        card("machine:mainframe-bureau", "mainframe bureau", 1955, 1995, "DM", 0.7),
        card("machine:steam-loom", "steam loom", 1785, 1930, "MM", 0.2),
        card("machine:packet-network", "packet network", 1969, None, "DM", 0.95),
        card("machine:platform-firm", "platform firm", 2005, None, "LM", 0.8),
        card("machine:solar-commons", "solar commons", 2015, None, "LM", 0.6),
        card("machine:guild-ledger", "guild ledger", 1400, 1700, "MM", 0.1),
        # Undated: must be excluded from both sides of the split.
        {
            "id": "machine:undated",
            "name": "undated machine",
            "description": "no dates",
            "parent_machine": "DM",
            "phase_in_parent": "latent",
            "t_active_start": None,
            "t_active_end": None,
            "currency_index": 0.5,
            "payload": "{}",
        },
    ]


class FakeAsk:
    """Stand-in for ``trunk.api.ask`` that records every invocation."""

    def __init__(self, text: str = "The packet network absorbs it.", **overrides: Any):
        self.text = text
        self.calls: list[dict[str, Any]] = []
        self.overrides = overrides

    def __call__(self, question: str, **kwargs: Any) -> SimpleNamespace:
        self.calls.append({"question": question, **kwargs})
        return SimpleNamespace(
            text=self.text,
            cited_card_ids=["machine:telephone-network", "machine:packet-network"],
            sidecar={
                "citations": [{"kind": "machine", "arguments": {}}],
                "inline_citations": {"unresolved": []},
                "ontological_path": (
                    {"grammar": kwargs.get("context_assembler") and "causal_chain@v1"}
                    if kwargs.get("context_assembler")
                    else None
                ),
            },
            trace_id="trace-1",
            trace_path=None,
            turn_count=3,
            stop_reason="final",
            provider="fake",
            model="fake-model",
            corpus_manifest_hash="corpus-abc",
            context_assembler="path:causal_chain"
            if kwargs.get("context_assembler")
            else "digest",
            **self.overrides,
        )


class FakeJudge:
    """Stand-in for the Opus judge. Returns whatever ``replies`` supplies."""

    def __init__(self, *replies: str, default: str | None = None):
        self.replies = list(replies)
        self.default = default
        self.calls: list[dict[str, Any]] = []

    def __call__(self, *, system: str, user: str, schema: dict[str, Any]) -> str:
        self.calls.append({"system": system, "user": user, "schema": schema})
        if self.replies:
            return self.replies.pop(0)
        if self.default is not None:
            return self.default
        return verdict_json(schema)


def verdict_json(schema: dict[str, Any], score: float = 0.6, **overrides: Any) -> str:
    """A schema-shaped verdict, so a fake never has to hardcode dimensions."""
    names = sorted(schema["properties"]["dimensions"]["properties"])
    body: dict[str, Any] = {
        "score": score,
        "dimensions": {name: score for name in names},
        "hard_fails": [],
        "leakage_check": "no post-pivot specifics found",
        "findings": ["fixture verdict"],
        "summary": "fixture",
    }
    body.update(overrides)
    return json.dumps(body)


@pytest.fixture
def fake_ask() -> FakeAsk:
    return FakeAsk()


@pytest.fixture
def params(tmp_path) -> dict[str, Any]:
    """A two-arm slate with generous budgets and a temp-dir cache."""
    return {
        "pivot_year": 1963,
        "target_year": 2026,
        "holdout": {"eras": ["DM", "LM"]},
        "slate": {
            "id": "test-slate",
            "max_questions": 1,
            "arms": [
                {"head": "query", "grammar": None},
                {"head": "prophecy", "register": "seldon", "grammar": None},
            ],
        },
        "run": {
            "enabled": True,
            "max_runnable_cells": 5,
            "cache_dir": str(tmp_path / "cache"),
            "write_trace": False,
        },
        "judge": {
            "enabled": True,
            "model": "test-judge",
            "max_calls": 10,
            "cache_dir": str(tmp_path / "cache"),
        },
        "calibration": {"anchor_count": 1, "replicas": 2, "drift_threshold": 0.1},
    }
