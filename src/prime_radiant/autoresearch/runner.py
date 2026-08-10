"""Run tournament cells through the trunk — resumably, and within budget.

This is the only module in the harness that touches
:func:`prime_radiant.trunk.api.ask`, and it touches it through an injected
``ask_fn`` so the whole tournament is testable with no network.

Three behaviours matter here:

**Availability is detected, never assumed.** ``head`` is resolved against
:mod:`prime_radiant.trunk.heads` and ``grammar`` against
:mod:`prime_radiant.ontology.grammars` *at run time*. An unbuilt head or an
unknown grammar produces a ``skipped`` run carrying the registry's own
explanation — the same slate written today runs more of itself tomorrow.

**Resume is a cache hit, not a bookkeeping flag.** Each cell's cache key
covers the corpus manifest, the provider/model ids and the head prompt's
hash, so "already done" and "still valid" are the same question.

**Budget defers, it does not shrink.** When ``max_runnable_cells`` is reached
the remaining runnable cells come back ``deferred`` with their run key already
computed, so the next run picks them up and the report can say what the slate
still owes.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from .cache import JsonCache
from .cells import CellRun, TournamentCell, text_hash

#: Reasons a cell can be skipped, as stable codes for the league table.
SKIP_HEAD_UNBUILT = "head_unbuilt"
SKIP_HEAD_UNKNOWN = "head_unknown"
SKIP_GRAMMAR_UNKNOWN = "grammar_unknown"
SKIP_BUDGET = "run_budget_exhausted"
SKIP_DISABLED = "runs_disabled"


def _default_ask_fn() -> Callable[..., Any]:
    from ..trunk.api import ask

    return ask


def head_availability() -> dict[str, dict[str, Any]]:
    """Snapshot of the head registry: which heads can run, and why not.

    Read fresh on every call. The prophecy head landing is a change to
    :mod:`prime_radiant.trunk.heads`, not to this harness.
    """
    from ..trunk.heads import HEADS

    return {
        name: {
            "implemented": spec.implemented,
            "missing_dependency": spec.missing_dependency,
            "registers": list(spec.registers),
            "accepts": list(spec.accepts),
        }
        for name, spec in HEADS.items()
    }


def _resolve_head(name: str) -> tuple[Any | None, str | None, str | None]:
    """``(spec, skip_code, skip_detail)`` — never raises."""
    from ..trunk.heads import get_head

    try:
        spec = get_head(name)
    except ValueError as exc:
        return None, SKIP_HEAD_UNKNOWN, str(exc)
    if not spec.implemented:
        return None, SKIP_HEAD_UNBUILT, spec.missing_dependency
    return spec, None, None


def _prompt_hash(spec: Any, cell: TournamentCell) -> str | None:
    """Hash of the exact head prompt this cell would be given.

    Part of the cache key: a reworded prophecy composer must invalidate every
    prophecy cell, and nothing else.
    """
    try:
        prompt = spec.load_prompt(
            register=cell.register, pivot_year=cell.pivot_year, hearer=cell.hearer
        )
    except Exception:  # noqa: BLE001 — a missing prompt file is a skip, not a crash
        return None
    return text_hash(prompt)


def _build_assembler(
    cell: TournamentCell, run_params: Mapping[str, Any]
) -> tuple[Any | None, str | None, str | None]:
    """``(assembler, skip_code, skip_detail)``. ``None`` assembler = trunk default."""
    if not cell.grammar:
        return None, None, None
    from ..ontology import PathContextAssembler, get_grammar

    try:
        grammar = get_grammar(cell.grammar)
    except ValueError as exc:
        return None, SKIP_GRAMMAR_UNKNOWN, str(exc)
    return (
        PathContextAssembler(
            grammar,
            char_budget=int(run_params.get("path_char_budget", 24_000)),
            fallback_to_digest=bool(run_params.get("path_fallback_to_digest", True)),
        ),
        None,
        None,
    )


def build_run_env(
    cell: TournamentCell, run_params: Mapping[str, Any], spec: Any | None
) -> dict[str, Any]:
    """The stamp that, with the cell hash, forms the cache key.

    Everything in here can change an answer without the cell changing:
    the model, the turn cap, the context budget, the prompt text, the corpus.
    """
    from ..trunk import config as trunk_config

    reasoning = trunk_config.reasoning_config(run_params.get("root"))
    assembler = f"path:{cell.grammar}" if cell.grammar else "digest"
    budget = (
        run_params.get("path_char_budget", 24_000)
        if cell.grammar
        else run_params.get("digest_char_budget", reasoning.get("digest_char_budget"))
    )
    return {
        "provider": reasoning.get("provider"),
        "model": reasoning.get("model"),
        "max_turns": int(run_params.get("max_turns") or reasoning.get("max_turns", 8)),
        "max_tokens": int(reasoning.get("max_tokens", 6144)),
        "context_assembler": assembler,
        "context_char_budget": int(budget or 0),
        "corpus_manifest_hash": cell.corpus_manifest_hash,
        "prompt_sha256": _prompt_hash(spec, cell) if spec is not None else None,
        "harness_version": HARNESS_VERSION,
    }


#: Bumped when a change to the harness would change a recorded run's meaning.
#: Part of every cache key, so a bump invalidates the corpus of runs on purpose.
HARNESS_VERSION = "ws5-tournament/v1"


def run_cell(
    cell: TournamentCell,
    *,
    run_params: Mapping[str, Any],
    cache: JsonCache,
    ask_fn: Callable[..., Any] | None = None,
    allow_live: bool = True,
) -> CellRun:
    """Run one cell, or explain in the returned record why it did not run."""
    spec, skip_code, skip_detail = _resolve_head(cell.head)
    if spec is None:
        return CellRun(
            cell=cell,
            status="skipped",
            skip_reason=f"{skip_code}: {skip_detail}",
            run_env=build_run_env(cell, run_params, None),
        )

    run_env = build_run_env(cell, run_params, spec)
    run_key = cell.run_key(run_env)

    cached = cache.get(run_key)
    if cached is not None:
        record = CellRun.model_validate(cached)
        record.cached = True
        return record

    assembler, skip_code, skip_detail = _build_assembler(cell, run_params)
    if skip_code is not None:
        return CellRun(
            cell=cell,
            status="skipped",
            skip_reason=f"{skip_code}: {skip_detail}",
            run_key=run_key,
            run_env=run_env,
        )

    if not allow_live:
        return CellRun(
            cell=cell,
            status="deferred",
            skip_reason=SKIP_BUDGET,
            run_key=run_key,
            run_env=run_env,
        )

    ask = ask_fn or _default_ask_fn()
    kwargs: dict[str, Any] = {
        "head": cell.head,
        "pivot_year": cell.pivot_year,
        "max_turns": run_env["max_turns"],
        "write_trace": bool(run_params.get("write_trace", True)),
    }
    if cell.register:
        kwargs["register"] = cell.register
    if cell.hearer:
        kwargs["hearer"] = cell.hearer
    if assembler is not None:
        kwargs["context_assembler"] = assembler
    elif run_params.get("digest_char_budget"):
        kwargs["digest_char_budget"] = int(run_params["digest_char_budget"])
    if run_params.get("db_path"):
        kwargs["db_path"] = run_params["db_path"]
    if run_params.get("root"):
        kwargs["root"] = run_params["root"]

    started = time.monotonic()
    try:
        result = ask(cell.question, **kwargs)
    except NotImplementedError as exc:
        # A dependency landed as "registered but not wired" — same class of
        # outcome as an unbuilt head, so it is a skip, not a failure.
        return CellRun(
            cell=cell,
            status="skipped",
            skip_reason=f"{SKIP_HEAD_UNBUILT}: {exc}",
            run_key=run_key,
            run_env=run_env,
        )
    except Exception as exc:  # noqa: BLE001 — one bad cell must not kill the slate
        return CellRun(
            cell=cell,
            status="error",
            skip_reason=f"{type(exc).__name__}: {exc}",
            run_key=run_key,
            run_env=run_env,
            duration_s=round(time.monotonic() - started, 3),
        )

    record = CellRun(
        cell=cell,
        status="ok",
        run_key=run_key,
        run_env=run_env,
        text=getattr(result, "text", "") or "",
        cited_card_ids=list(getattr(result, "cited_card_ids", []) or []),
        sidecar=dict(getattr(result, "sidecar", {}) or {}),
        trace_id=getattr(result, "trace_id", None),
        trace_path=getattr(result, "trace_path", None),
        turn_count=int(getattr(result, "turn_count", 0) or 0),
        stop_reason=getattr(result, "stop_reason", None),
        provider=getattr(result, "provider", None) or run_env.get("provider"),
        model=getattr(result, "model", None) or run_env.get("model"),
        corpus_manifest_hash=getattr(result, "corpus_manifest_hash", None)
        or cell.corpus_manifest_hash,
        prompt_sha256=run_env.get("prompt_sha256"),
        context_assembler=getattr(result, "context_assembler", None)
        or run_env.get("context_assembler"),
        duration_s=round(time.monotonic() - started, 3),
    )
    cache.put(run_key, record.model_dump(mode="json"))
    return record


def run_slate(
    cells: Sequence[TournamentCell],
    *,
    run_params: Mapping[str, Any],
    ask_fn: Callable[..., Any] | None = None,
) -> list[CellRun]:
    """Run every cell in slate order, honouring the live-run budget.

    Cached and skipped cells cost nothing and do not consume the budget —
    only a cell that actually reaches ``ask()`` does. That is what makes a
    long slate affordable in slices: each run picks up where the last stopped.
    """
    cache = JsonCache(
        Path(run_params.get("cache_dir", "data/07_model_output/autoresearch/cache")),
        "runs",
        enabled=bool(run_params.get("cache_enabled", True)),
    )
    enabled = bool(run_params.get("enabled", True))
    budget = run_params.get("max_runnable_cells")
    remaining = int(budget) if budget is not None else None

    runs: list[CellRun] = []
    for cell in cells:
        if not enabled:
            spec, _, _ = _resolve_head(cell.head)
            env = build_run_env(cell, run_params, spec)
            runs.append(
                CellRun(
                    cell=cell,
                    status="deferred",
                    skip_reason=SKIP_DISABLED,
                    run_key=cell.run_key(env),
                    run_env=env,
                )
            )
            continue

        allow_live = remaining is None or remaining > 0
        record = run_cell(
            cell,
            run_params=run_params,
            cache=cache,
            ask_fn=ask_fn,
            allow_live=allow_live,
        )
        # Only a live call spends budget: cache hits, skips and deferrals are free.
        if remaining is not None and record.status in {"ok", "error"} and not record.cached:
            remaining -= 1
        runs.append(record)
    return runs


__all__ = [
    "HARNESS_VERSION",
    "SKIP_BUDGET",
    "SKIP_DISABLED",
    "SKIP_GRAMMAR_UNKNOWN",
    "SKIP_HEAD_UNBUILT",
    "SKIP_HEAD_UNKNOWN",
    "build_run_env",
    "head_availability",
    "run_cell",
    "run_slate",
]
