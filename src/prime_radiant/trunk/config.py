"""Project paths + the ``reasoning:`` config block.

The trunk API runs both inside Kedro (the digest node) and outside it (the
``ask`` CLI), so it cannot rely on a Kedro session being open. This module
reads ``conf/base/parameters.yml`` directly with PyYAML and overlays
``conf/local/parameters.yml`` when present — the same precedence Kedro's
``OmegaConfigLoader`` applies for these two files, minus the templating we
don't use.

Every getter falls back to a hardcoded default so the trunk still runs from
a checkout with no ``conf/`` at all (e.g. an installed wheel).
"""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

# src/prime_radiant/trunk/config.py → repo root (same convention as
# tools/construction.py).
_REPO_ROOT = Path(__file__).resolve().parents[3]

DEFAULT_REASONING: dict[str, Any] = {
    "provider": "cf_workers",
    "model": "@cf/google/gemma-4-26b-a4b-it",
    "max_turns": 8,
    # Matches reasoning.adapter.DEFAULT_MAX_TOKENS — Gemma 4's reasoning
    # channel truncates content at 2048 on real corpus questions.
    "max_tokens": 6144,
    "digest_char_budget": 60_000,
    # Seconds to wait for one turn's first byte. The old 60s sat *inside* real
    # turn latency (a causal_chain turn measured 93s; a story cell timed out at
    # 98s), so it turned slow-but-healthy runs into retries. Mirrors
    # cf_workers.DEFAULT_READ_TIMEOUT.
    "read_timeout_s": 180,
}

DEFAULT_DUCKDB_PATH = "data/08_reporting/prime_radiant.duckdb"
DEFAULT_TRACE_DIR = "data/08_reporting/traces"
DEFAULT_DIGEST_MD = "data/08_reporting/corpus_digest.md"
DEFAULT_DIGEST_JSONL = "data/08_reporting/corpus_digest.jsonl"


def project_root() -> Path:
    """Repo root, overridable with ``PRIME_RADIANT_ROOT`` (used by tests)."""
    env = os.environ.get("PRIME_RADIANT_ROOT")
    return Path(env).resolve() if env else _REPO_ROOT


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return {}
    return data if isinstance(data, dict) else {}


@lru_cache(maxsize=8)
def _params_for(root: str) -> dict[str, Any]:
    base = _read_yaml(Path(root) / "conf" / "base" / "parameters.yml")
    local = _read_yaml(Path(root) / "conf" / "local" / "parameters.yml")
    merged = dict(base)
    for key, value in local.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = {**merged[key], **value}
        else:
            merged[key] = value
    return merged


def load_params(root: Path | str | None = None) -> dict[str, Any]:
    """Merged ``conf/base`` + ``conf/local`` parameters (cached per root)."""
    return dict(_params_for(str(Path(root) if root else project_root())))


def reasoning_config(root: Path | str | None = None) -> dict[str, Any]:
    """The ``reasoning:`` block, with every key defaulted.

    Unknown keys are preserved — they are forwarded to the adapter factory,
    which is how a future provider gets its own knobs without a code change
    here.
    """
    block = load_params(root).get("reasoning") or {}
    if not isinstance(block, dict):
        block = {}
    return {**DEFAULT_REASONING, **block}


def _resolve(root: Path, value: str) -> Path:
    p = Path(value)
    return p if p.is_absolute() else root / p


def duckdb_path(root: Path | str | None = None) -> Path:
    """Corpus DuckDB file (``duckdb_path`` parameter)."""
    base = Path(root) if root else project_root()
    return _resolve(base, str(load_params(base).get("duckdb_path") or DEFAULT_DUCKDB_PATH))


def digest_paths(root: Path | str | None = None) -> tuple[Path, Path]:
    """``(corpus_digest.md, corpus_digest.jsonl)`` artifact paths."""
    base = Path(root) if root else project_root()
    params = load_params(base)
    md = str(params.get("corpus_digest_md_path") or DEFAULT_DIGEST_MD)
    jsonl = str(params.get("corpus_digest_jsonl_path") or DEFAULT_DIGEST_JSONL)
    return _resolve(base, md), _resolve(base, jsonl)


def trace_dir(root: Path | str | None = None) -> Path:
    """Directory the ``ask`` CLI writes reasoning traces into."""
    base = Path(root) if root else project_root()
    return _resolve(base, str(load_params(base).get("trace_dir") or DEFAULT_TRACE_DIR))


def ref_year(root: Path | str | None = None) -> int:
    """Reference "now" for the query tools (``ref_year`` parameter)."""
    value = load_params(root).get("ref_year", 2026)
    try:
        return int(value)
    except (TypeError, ValueError):
        return 2026


def publish_threshold(root: Path | str | None = None) -> float:
    """The §15.2 armed-fraction publication threshold (``prophecy.publish_threshold``).

    Plan open question 5 is user-owned and undecided, so the number is
    configuration rather than a constant in the head: moving the vault's
    threshold must never require a code change. The default is the Divergence
    Ledger's, so head and seal agree unless the config says otherwise.
    """
    block = load_params(root).get("prophecy") or {}
    value = block.get("publish_threshold") if isinstance(block, dict) else None
    if value is None:
        from ..divergence.register import DEFAULT_PUBLISH_THRESHOLD

        return float(DEFAULT_PUBLISH_THRESHOLD)
    try:
        return float(value)
    except (TypeError, ValueError):
        from ..divergence.register import DEFAULT_PUBLISH_THRESHOLD

        return float(DEFAULT_PUBLISH_THRESHOLD)


def panel_config(root: Path | str | None = None) -> dict[str, Any]:
    """The ``panel:`` block (WS6, plan §11), with every key defaulted.

    ``max_lenses`` is a **budget** control, not a taste one: a panel of N
    lenses costs N head runs plus one synthesis call, so the cap decides how
    much one ``ask`` may spend. It lives in configuration because the right
    number depends on the provider's price and latency, not on the code.
    ``answer_char_budget`` bounds how much of each lens answer travels into
    the synthesis prompt, which is what keeps that one call from growing with
    the panel.
    """
    from .panel import DEFAULT_ANSWER_CHAR_BUDGET, DEFAULT_MAX_LENSES

    block = load_params(root).get("panel") or {}
    if not isinstance(block, dict):
        block = {}
    defaults = {
        "max_lenses": DEFAULT_MAX_LENSES,
        "answer_char_budget": DEFAULT_ANSWER_CHAR_BUDGET,
    }
    merged = {**defaults, **block}
    for key, fallback in defaults.items():
        try:
            merged[key] = int(merged[key])
        except (TypeError, ValueError):
            merged[key] = fallback
    return merged


__all__ = [
    "DEFAULT_REASONING",
    "digest_paths",
    "panel_config",
    "duckdb_path",
    "load_params",
    "project_root",
    "publish_threshold",
    "reasoning_config",
    "ref_year",
    "trace_dir",
]
