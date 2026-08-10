"""The trunk API — ``ask(question, head=…)``.

Plan §4 (`docs/PLAN_TRUNK_AND_HEADS.md`): *the missing runnable entrypoint,
built model-agnostic. Assembles: system prompt (per head) + corpus digest +
tool schemas; drives the multi-turn tool loop via the adapter; returns text +
trace path + cited card ids + structured sidecar.*

Two seams meet here and neither is the loop's business:

- **which model reasons** — :mod:`prime_radiant.reasoning.adapter` (invariant 4)
- **what the model sees** — :mod:`prime_radiant.trunk.context` (plan §16), so
  WS7's ontological context packer can replace the digest-based assembler
  without touching ``ask`` or any head.

The loop lives here rather than in the provider client so that swapping models
touches nothing but :mod:`prime_radiant.reasoning.adapter`. One turn is:

    adapter.complete(messages, tools) → AssistantTurn
        ├─ tool_calls → dispatcher.dispatch(...) → role="tool" messages → next turn
        └─ no tool_calls → that content is the head's answer; stop

Determinism (invariant 1) belongs to the tools, not to this loop: the model's
turn sequence varies, but every tool call it makes returns the same result for
the same DB state. Citability (invariant 2) is enforced by the head prompt and
recorded here — ``cited_card_ids`` is derived from the ``cite_*`` calls that
actually reached the dispatcher, not from the model's prose.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any, Sequence

import duckdb
from pydantic import BaseModel, Field

from ..reasoning.adapter import AssistantTurn, ReasoningAdapter, build_adapter
from ..tools import citation
from ..tools.dispatcher import ToolContext, dispatch
from ..tools.schemas import TOOL_SCHEMAS
from . import config as trunk_config
from .atlas_view import build_atlas_view
from .citations import InlineCitationReport, verify_inline_citations
from .context import (
    ContextAssembler,
    ContextBundle,
    DigestContextAssembler,
    build_system_prompt,
)
from .heads import HeadSpec, resolve_head
from .hindcast import HindcastPolicy, HindcastRedactor, build_policy
from .panel import (
    Lens,
    PanelError,
    PanelOutcome,
    lens_conditioned_prompt,
    resolve_lens,
    resolve_panel,
    run_panel,
)
from .prediction import finalize as prediction_finalize
from .prophecy import DEFAULT_PUBLISH_THRESHOLD
from .prophecy import finalize as prophecy_finalize
from .prophecy import seal_prophecy
from .story import story_sidecar

#: Argument keys of the ``cite_*`` tools that name a card.
_CITED_ID_KEYS = ("id", "card_id", "src", "dst")


class TrunkError(RuntimeError):
    """Raised when the trunk cannot run the request (bad corpus, bad args)."""


class ToolCallRecord(BaseModel):
    """One dispatched tool call and the envelope it returned."""

    turn: int
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    response: dict[str, Any] = Field(default_factory=dict)
    call_id: str | None = None
    #: Which lens's leg made this call, on a panel run (WS6, plan §11). ``None``
    #: on an ordinary run — a merged panel trace is otherwise indistinguishable
    #: from one long run, and the four disclosure levels need to tell the legs
    #: apart without re-reading the per-lens trace files.
    lens: str | None = None

    @property
    def ok(self) -> bool:
        return "error" not in self.response


class HeadResult(BaseModel):
    """What every head returns, whatever its register or output shape."""

    head: str
    text: str
    cited_card_ids: list[str] = Field(default_factory=list)
    trace: list[ToolCallRecord] = Field(default_factory=list)
    sidecar: dict[str, Any] = Field(default_factory=dict)

    # --- run metadata ------------------------------------------------------ #
    trace_id: str | None = None
    trace_path: str | None = None
    turn_count: int = 0
    stop_reason: str = "final"
    provider: str | None = None
    model: str | None = None
    corpus_manifest_hash: str | None = None
    #: Which context assembler ran, and where each context section came from
    #: (plan §16) — an answer is traceable to what it was shown, not only to
    #: what it cited.
    context_assembler: str | None = None
    context_provenance: dict[str, str] = Field(default_factory=dict)

    @property
    def cited(self) -> bool:
        """Invariant 2 check: did this output cite anything at all?"""
        return bool(self.cited_card_ids)


# --------------------------------------------------------------------------- #
# The loop                                                                     #
# --------------------------------------------------------------------------- #


def ask(
    question: str,
    head: str = "query",
    register: str | None = None,
    pivot_year: int | None = None,
    hearer: str | None = None,
    panel: Sequence[str] | None = None,
    adapter: ReasoningAdapter | None = None,
    db_path: str | Path | None = None,
    *,
    lens: str | None = None,
    context_assembler: ContextAssembler | None = None,
    conn: Any | None = None,
    max_turns: int | None = None,
    ref_year: int | None = None,
    hindcast: bool | None = None,
    trace_dir: str | Path | None = None,
    write_trace: bool = True,
    digest_char_budget: int | None = None,
    root: Path | str | None = None,
    seal: bool = False,
    seal_options: Any | None = None,
) -> HeadResult:
    """Ask the trunk a question through one of its heads.

    Parameters
    ----------
    question:
        The user's question, verbatim.
    head:
        ``query``, ``prediction``, ``prophecy`` or ``story``. A head that is
        registered but not built raises ``NotImplementedError`` naming the
        workstream it waits on.
    register:
        Prophecy/story register (decision G). Rejected for heads that don't
        take one.
    pivot_year:
        Reason as of this year (hindcast instances, plan §10). Under the
        prediction head this also *enforces* the year — see ``hindcast``.
    hindcast:
        Filter the world to ``pivot_year``: the packed context loses every
        card that had not begun by then, and the query tools return redaction
        notices instead of post-pivot rows
        (:mod:`prime_radiant.trunk.hindcast`). ``None`` (the default) resolves
        from the head registry — on today's registry that means **on for the
        prediction head, off for every other**. Pass ``True`` to force it on
        for any head with a pivot year, ``False`` to force it off. It never
        turns on without a pivot year: there is no year to stand in.
    hearer:
        Who the output addresses — the Delphic register's second person.
    panel:
        Lens names for WS6 panels of priors (plan §11) — e.g.
        ``["material", "institutional", "insurgent"]``. The head runs once per
        lens, each leg a normal cited run, and one further call extracts where
        the lenses diverge. The returned ``HeadResult`` is the *synthesis*:
        its text is the consensus-plus-branches reading, its citations are the
        union of the legs', and ``sidecar["panel"]`` carries the branch map and
        every leg's answer (:mod:`prime_radiant.trunk.panel`). A panel of N
        lenses costs N head runs plus one call, so the size is capped by
        ``panel.max_lenses``.
    lens:
        Run a single leg under one lens. Set by the panel machinery for each
        leg; a caller may also pass it directly to see one prior's reading on
        its own. Mutually exclusive with ``panel``.
    adapter:
        Reasoning adapter. Defaults to the ``reasoning:`` block of
        ``conf/base/parameters.yml`` (Gemma via CF Workers AI, decision C).
    db_path:
        Corpus DuckDB. Defaults to the ``duckdb_path`` parameter.
    context_assembler:
        What the model gets to see (plan §16). Defaults to the head's own
        assembler (:attr:`~prime_radiant.trunk.heads.HeadSpec.context_assembler_fn`
        — the prophecy head packs a ledger brief) and otherwise to
        :class:`~prime_radiant.trunk.context.DigestContextAssembler`; WS7's
        ontological packer plugs in here.
    seal:
        Seal the result into the Divergence Ledger (WS3, plan §8). **Off by
        default and never implied**: the §15.2 vault rule decides whether an
        entry is published or vaulted, but sealing at all is the caller's
        decision. ``seal_options`` forwards keyword arguments to
        :func:`prime_radiant.trunk.prophecy.seal_prophecy` (``entry_id``,
        ``review_date``, ``registry_path``, ``publish_threshold``).

    Keyword-only extras (beyond the plan's signature) exist for testing and
    embedding: ``conn`` (an already-open DuckDB connection — used by the test
    suite's in-memory fixture), ``max_turns``, ``ref_year``, ``trace_dir``,
    ``write_trace``, ``digest_char_budget`` and ``root`` (project root).
    """
    if not question or not question.strip():
        raise TrunkError("question must be a non-empty string")

    spec = resolve_head(head)

    if panel and lens:
        raise TrunkError(
            "panel= and lens= are mutually exclusive: a panel run sets each "
            "leg's lens itself"
        )
    if panel and seal:
        raise TrunkError(
            "a panel result cannot be sealed: the Divergence Ledger (WS3) "
            "seals one prophecy with one trigger set, and a panel's output is "
            "a branch map over several. Seal a single-lens run instead."
        )
    if register and "register" not in spec.accepts:
        raise TrunkError(
            f"the {spec.name!r} head does not take a register "
            f"(registers apply to: prophecy, story)"
        )
    if register and spec.registers and register.lower() not in spec.registers:
        raise TrunkError(
            f"unknown register {register!r} for head {spec.name!r}; "
            f"available: {list(spec.registers)}"
        )

    root_path = Path(root) if root else trunk_config.project_root()
    reasoning_cfg = trunk_config.reasoning_config(root_path)
    effective_ref_year = ref_year if ref_year is not None else trunk_config.ref_year(root_path)
    effective_max_turns = max_turns if max_turns is not None else int(reasoning_cfg["max_turns"])

    lens_spec: Lens | None = None
    if lens:
        try:
            lens_spec = resolve_lens(lens)
        except PanelError as exc:
            raise TrunkError(str(exc)) from exc

    # A panel is N of the runs below plus one more call over their outputs. It
    # is dispatched here — before the assembler, the policy and the connection
    # are resolved — so that each leg resolves its own, exactly as a lone run
    # would: the legs must differ *only* in their lens.
    if panel:
        panel_cfg = trunk_config.panel_config(root_path)
        try:
            lenses = resolve_panel(panel, max_lenses=int(panel_cfg["max_lenses"]))
        except PanelError as exc:
            raise TrunkError(str(exc)) from exc
        if adapter is None:
            adapter = _default_adapter(reasoning_cfg)
        return _ask_panel(
            question,
            spec=spec,
            lenses=lenses,
            adapter=adapter,
            conn=conn,
            db_path=db_path,
            root_path=root_path,
            reasoning_cfg=reasoning_cfg,
            panel_cfg=panel_cfg,
            ref_year=effective_ref_year,
            trace_dir=trace_dir,
            write_trace=write_trace,
            leg_kwargs={
                "head": spec.name,
                "register": register,
                "pivot_year": pivot_year,
                "hearer": hearer,
                "db_path": db_path,
                "context_assembler": context_assembler,
                "max_turns": max_turns,
                "ref_year": ref_year,
                "hindcast": hindcast,
                "trace_dir": trace_dir,
                "write_trace": write_trace,
                "digest_char_budget": digest_char_budget,
                "root": root_path,
            },
        )

    # The hindcast decision is made once, here, and everything downstream reads
    # it: the assembler filters, the tools redact, and the tools' "now" becomes
    # the pivot year (a tool asked what is current answers for the year the run
    # is standing in, not for 2026).
    policy: HindcastPolicy | None = build_policy(
        pivot_year,
        enabled=spec.hindcast_default if hindcast is None else bool(hindcast),
    )
    if policy is not None:
        effective_ref_year = policy.pivot_year

    if context_assembler is None and spec.context_assembler_fn is not None:
        context_assembler = spec.context_assembler_fn(
            pivot_year=pivot_year, register=register, root=root_path
        )
    if context_assembler is None:
        context_assembler = DigestContextAssembler(
            char_budget=(
                digest_char_budget
                if digest_char_budget is not None
                else int(reasoning_cfg["digest_char_budget"])
            )
        )

    if adapter is None:
        adapter = _default_adapter(reasoning_cfg)

    owned_conn = False
    if conn is None:
        conn = _connect(db_path, root_path)
        owned_conn = True

    trace_id = uuid.uuid4().hex
    try:
        bundle: ContextBundle = context_assembler.assemble(
            question,
            spec,
            conn,
            ref_year=effective_ref_year,
            pivot_year=pivot_year,
            register=register,
            hearer=hearer,
            root=root_path,
            hindcast=policy,
        )
        system_prompt = build_system_prompt(
            spec,
            bundle,
            register=register,
            pivot_year=pivot_year,
            hearer=hearer,
        )
        # The lens goes on last (plan §11): same head, same tools, same corpus,
        # one prior held for the whole run. Its prompt is read from the
        # checkout, not from ``root`` — lens prompts are source, like the head
        # prompts, while ``root`` points at a run's data.
        if lens_spec is not None:
            system_prompt = lens_conditioned_prompt(
                system_prompt, lens_spec, max_turns=effective_max_turns
            )
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question.strip()},
        ]
        redactor = HindcastRedactor(conn, policy) if policy is not None else None
        tool_context = ToolContext(
            duckdb_conn=conn,
            trace_id=trace_id,
            ref_year=effective_ref_year,
            redactor=redactor,
        )
        records, assistant_turns, text, stop_reason, turn_count = _run_loop(
            adapter=adapter,
            messages=messages,
            context=tool_context,
            max_turns=effective_max_turns,
            max_tokens=int(reasoning_cfg["max_tokens"]),
        )
        # Gemma cites as inline text markers more reliably than via cite_*
        # tool calls; verify those claims against the KG while the connection
        # is still open (trunk invariant 2 — only KG-vouched ids count).
        inline_report: InlineCitationReport = verify_inline_citations(text, conn)
    finally:
        if owned_conn:
            conn.close()

    cited = _cited_card_ids(records)
    for card_id in inline_report.verified_card_ids:
        if card_id not in cited:
            cited.append(card_id)

    # The prophecy head reads its own structured half back out of the model's
    # output (trigger set, window, armed fraction), verifies what the corpus
    # can vouch for, and applies the §15.2 vault rule. It rewrites ``text``:
    # the sidecar block leaves the prose, and an unarmed prophecy gains the
    # §15.4 watchlist notice. The raw turn is still in the trace.
    extra_sidecar: dict[str, Any] = {}
    if spec.name == "prophecy":
        text, extra_sidecar = prophecy_finalize(
            text,
            records=records,
            register=register,
            pivot_year=pivot_year,
            hearer=hearer,
            cited_card_ids=cited,
            context_sidecar=bundle.sidecar,
            publish_threshold=trunk_config.publish_threshold(root_path),
        )
    # The prediction head does the same for its own shape: it reads the dated
    # claim, horizon, probability and discriminator back out of the output,
    # vouches the signals against the corpus, and states plainly when what came
    # back cannot be graded (plan §15.4). It rewrites ``text`` only to strip
    # the sidecar block and, when the forecast is not falsifiable as stated, to
    # append that finding. The raw turn is still in the trace.
    elif spec.name == "prediction":
        text, extra_sidecar = prediction_finalize(
            text,
            records=records,
            pivot_year=pivot_year,
            cited_card_ids=cited,
            context_sidecar=bundle.sidecar,
            ref_year=effective_ref_year,
        )

    if policy is not None:
        extra_sidecar["hindcast"] = {
            **(bundle.sidecar.get("hindcast") or {"pivot_year": policy.pivot_year}),
            "tool_redaction": (
                redactor.notes.as_dict() if redactor is not None else None
            ),
        }

    # A leg of a panel says which prior it held, so a stored leg is readable
    # on its own — and so the panel's per-lens records are not the only place
    # that fact exists.
    if lens_spec is not None:
        extra_sidecar["lens"] = {
            "key": lens_spec.key,
            "title": lens_spec.title,
            "prior": lens_spec.prior,
            "lineage": lens_spec.lineage,
            "prompt_source": lens_spec.prompt_source,
        }

    sidecar = _build_sidecar(
        spec,
        records=records,
        register=register,
        pivot_year=pivot_year,
        hearer=hearer,
        trace_id=trace_id,
        inline_citations=inline_report.sidecar_entry(),
        context_sidecar=bundle.sidecar,
        cited_card_ids=cited,
        ref_year=effective_ref_year,
        extra=extra_sidecar,
    )
    result = HeadResult(
        head=spec.name,
        text=text,
        cited_card_ids=cited,
        trace=records,
        sidecar=sidecar,
        trace_id=trace_id,
        turn_count=turn_count,
        stop_reason=stop_reason,
        provider=getattr(adapter, "provider", None),
        model=getattr(adapter, "model", None),
        corpus_manifest_hash=bundle.corpus_manifest_hash,
        context_assembler=getattr(context_assembler, "name", None),
        context_provenance=bundle.provenance,
    )

    # Sealing before the trace is written, so the trace records the seal: a
    # sealed prophecy and the run that produced it are one artifact.
    if seal:
        options = dict(seal_options or {})
        options.setdefault("root", root_path)
        record = seal_prophecy(result, **options)
        result.sidecar["divergence_seal"] = {
            "entry_id": record.entry_id,
            "seq": record.seq,
            "status": record.status,
            "shape": record.shape,
            "review_date": record.review_date,
            "content_hash": record.content_hash,
            "record_hash": record.record_hash,
            "atlas_view": record.atlas_view,
        }

    if write_trace:
        result.trace_path = str(
            _write_trace(
                result,
                question=question,
                assistant_turns=assistant_turns,
                trace_dir=Path(trace_dir) if trace_dir else trunk_config.trace_dir(root_path),
            )
        )
    return result


def _default_adapter(reasoning_cfg: dict[str, Any]) -> ReasoningAdapter:
    """The adapter named by the ``reasoning:`` block (invariant 4)."""
    return build_adapter(
        provider=str(reasoning_cfg["provider"]),
        model=str(reasoning_cfg["model"]),
        max_tokens=int(reasoning_cfg["max_tokens"]),
        read_timeout=float(reasoning_cfg["read_timeout_s"]),
    )


def _ask_panel(
    question: str,
    *,
    spec: HeadSpec,
    lenses: Sequence[Lens],
    adapter: ReasoningAdapter,
    conn: Any | None,
    db_path: str | Path | None,
    root_path: Path,
    reasoning_cfg: dict[str, Any],
    panel_cfg: dict[str, Any],
    ref_year: int,
    trace_dir: str | Path | None,
    write_trace: bool,
    leg_kwargs: dict[str, Any],
) -> HeadResult:
    """Run one head under several lenses and return the synthesis (plan §11).

    The legs run sequentially through :func:`ask` itself — a leg is an
    ordinary run that happens to carry a lens — over **one** shared corpus
    connection, so a panel opens the DuckDB file once rather than once per
    prior. Each leg writes its own trace; the panel writes a further trace
    holding the merged tool calls, every leg's answer and the synthesis, which
    is what lets §17's four levels render from the panel record alone.
    """
    owned_conn = False
    if conn is None:
        conn = _connect(db_path, root_path)
        owned_conn = True

    trace_id = uuid.uuid4().hex
    register = leg_kwargs.get("register")
    pivot_year = leg_kwargs.get("pivot_year")
    hearer = leg_kwargs.get("hearer")
    try:
        def leg_ask(lens: Lens) -> HeadResult:
            return ask(
                question, lens=lens.key, adapter=adapter, conn=conn, **leg_kwargs
            )

        def synthesize(messages: list[dict[str, Any]]) -> str:
            # No tool schemas: the synthesist reads the legs' answers and may
            # not go back to the KG on its own. Everything it attributes is
            # checked against what the legs actually said.
            turn = adapter.complete(
                messages, None, max_tokens=int(reasoning_cfg["max_tokens"])
            )
            return turn.content or ""

        outcome: PanelOutcome = run_panel(
            question,
            head=spec.name,
            lenses=lenses,
            leg_ask=leg_ask,
            synthesize=synthesize,
            max_lenses=int(panel_cfg["max_lenses"]),
            answer_char_budget=int(panel_cfg["answer_char_budget"]),
        )
        # The synthesis prose is checked like any other head output: a marker
        # naming a card the KG cannot vouch for is not a citation.
        inline_report = verify_inline_citations(outcome.text, conn)
    except PanelError as exc:
        raise TrunkError(str(exc)) from exc
    finally:
        if owned_conn:
            conn.close()

    cited = list(outcome.cited_card_ids)
    for card_id in inline_report.verified_card_ids:
        if card_id not in cited:
            cited.append(card_id)

    sidecar = _build_sidecar(
        spec,
        records=outcome.trace,
        register=register,
        pivot_year=pivot_year,
        hearer=hearer,
        trace_id=trace_id,
        inline_citations=inline_report.sidecar_entry(),
        cited_card_ids=cited,
        ref_year=ref_year,
        extra={"panel": outcome.panel_sidecar},
    )
    # The panel logged no claims of its own — each leg wrote its own claim log,
    # so point at those rather than at a file the panel never created.
    sidecar["citation_log"] = None
    sidecar["citation_logs"] = [
        entry["citation_log"]
        for entry in outcome.panel_sidecar["per_lens"].values()
        if entry.get("citation_log")
    ]

    first = outcome.first_leg
    result = HeadResult(
        head=spec.name,
        text=outcome.text,
        cited_card_ids=cited,
        trace=list(outcome.trace),
        sidecar=sidecar,
        trace_id=trace_id,
        turn_count=outcome.turn_count,
        stop_reason=outcome.stop_reason,
        provider=getattr(adapter, "provider", None),
        model=getattr(adapter, "model", None),
        corpus_manifest_hash=getattr(first, "corpus_manifest_hash", None),
        context_assembler=getattr(first, "context_assembler", None),
        context_provenance=getattr(first, "context_provenance", None) or {},
    )
    if write_trace:
        turns = [
            {"turn": index, "lens": leg.key, "content": leg.text}
            for index, leg in enumerate(outcome.legs, start=1)
        ]
        turns.append(
            {
                "turn": len(outcome.legs) + 1,
                "lens": None,
                "role": "panel_synthesis",
                "content": outcome.text,
            }
        )
        result.trace_path = str(
            _write_trace(
                result,
                question=question,
                assistant_turns=turns,
                trace_dir=Path(trace_dir) if trace_dir else trunk_config.trace_dir(root_path),
            )
        )
    return result


def _connect(db_path: str | Path | None, root: Path) -> Any:
    """Open the corpus DuckDB read-only — a head run never mutates the trunk."""
    path = Path(db_path) if db_path else trunk_config.duckdb_path(root)
    if not path.is_file():
        raise TrunkError(
            f"corpus DuckDB not found at {path}. Build it with "
            "`uv run kedro run --pipeline=ingest_cards` (offline)."
        )
    conn = duckdb.connect(str(path), read_only=True)
    try:
        conn.execute("LOAD vss;")
    except duckdb.Error:
        # VSS only matters for retrieve_similar; the other tools work without it.
        pass
    return conn


def _run_loop(
    *,
    adapter: ReasoningAdapter,
    messages: list[dict[str, Any]],
    context: ToolContext,
    max_turns: int,
    max_tokens: int,
) -> tuple[list[ToolCallRecord], list[dict[str, Any]], str, str, int]:
    """Drive the multi-turn tool loop. Returns (records, turns, text, stop, n)."""
    records: list[ToolCallRecord] = []
    assistant_turns: list[dict[str, Any]] = []
    last_content: str | None = None
    stop_reason = "max_turns"
    turn = 0

    for turn in range(1, max_turns + 1):
        result: AssistantTurn = adapter.complete(
            messages, TOOL_SCHEMAS, max_tokens=max_tokens
        )
        messages.append(result.to_message())
        if result.content:
            last_content = result.content
            assistant_turns.append({"turn": turn, "content": result.content})

        if result.is_final:
            stop_reason = "final"
            break

        for call in result.tool_calls:
            response = dispatch(
                {"name": call.name, "arguments": call.arguments}, context
            )
            records.append(
                ToolCallRecord(
                    turn=turn,
                    name=call.name,
                    arguments=call.arguments,
                    response=response,
                    call_id=call.id,
                )
            )
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(response, ensure_ascii=False, default=str),
                }
            )

    text = last_content or (
        "The head produced no final answer within "
        f"{max_turns} turns (stopped after {len(records)} tool calls)."
    )
    return records, assistant_turns, text, stop_reason, turn


def _cited_card_ids(records: Sequence[ToolCallRecord]) -> list[str]:
    """Card ids the run actually cited, in citation order, deduped.

    Only successful ``cite_*`` dispatches count — a rejected citation (unknown
    card id) must not appear as evidence.
    """
    seen: dict[str, None] = {}
    for record in records:
        if not record.name.startswith("cite_") or not record.ok:
            continue
        for key in _CITED_ID_KEYS:
            value = record.arguments.get(key)
            if isinstance(value, str) and ":" in value:
                seen.setdefault(value, None)
        for value in record.arguments.get("path") or []:
            if isinstance(value, str) and ":" in value:
                seen.setdefault(value, None)
    return list(seen)


def _build_sidecar(
    spec: HeadSpec,
    *,
    records: Sequence[ToolCallRecord],
    register: str | None,
    pivot_year: int | None,
    hearer: str | None,
    trace_id: str,
    inline_citations: dict[str, Any] | None = None,
    context_sidecar: dict[str, Any] | None = None,
    cited_card_ids: Sequence[str] = (),
    ref_year: int | None = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Head-shaped structured output beside the prose.

    The query head's sidecar is its citation log plus the retrieval calls it
    made; later heads fill their own ``sidecar_fields`` (trigger sets, armed
    fractions, tolerance bands).

    ``context_sidecar`` carries whatever the context assembler contributed
    (:attr:`prime_radiant.trunk.context.ContextBundle.sidecar`) — WS7's path
    packer uses it to record ``ontological_path`` (plan §16.2.4). It is merged
    before the head-level keys so an explicit head parameter always wins.

    ``extra`` is a head's own post-run block, already computed by the head
    (the prophecy head's trigger set / armed fraction / vault verdict). It is
    merged after the context assembler's keys and before ``atlas_view``, so a
    head's reading of the run wins over the assembler's.

    Two entries are added for **every** head. The story head's narrator /
    constraint pack (plan §12) when that is the head running, and — always —
    ``atlas_view``, the plan §18.2 deep link back to the map showing how the
    output was arrived at. It is built last because it reads the sidecar keys
    the earlier steps produced (``ontological_path``).
    """
    citations = [
        {
            "kind": record.name.removeprefix("cite_"),
            "arguments": record.arguments,
            "claim_id": (record.response.get("result") or {}).get("claim_id")
            if isinstance(record.response.get("result"), dict)
            else None,
        }
        for record in records
        if record.name.startswith("cite_") and record.ok
    ]
    queries = [
        {"tool": record.name, "arguments": record.arguments, "ok": record.ok}
        for record in records
        if not record.name.startswith("cite_")
    ]
    sidecar: dict[str, Any] = {
        "citations": citations,
        "queries": queries,
        "citation_log": str(citation.TRACE_DIR / f"{trace_id}.jsonl"),
        "expected_fields": list(spec.sidecar_fields),
    }
    if context_sidecar:
        sidecar.update(context_sidecar)
    if inline_citations is not None:
        sidecar["inline_citations"] = inline_citations
    if register:
        sidecar["register"] = register
    if pivot_year is not None:
        sidecar["pivot_year"] = pivot_year
    if hearer:
        sidecar["hearer"] = hearer
    if spec.name == "story":
        sidecar.update(
            story_sidecar(
                records,
                register=register,
                pivot_year=pivot_year,
                cited_card_ids=cited_card_ids,
            )
        )
    if extra:
        sidecar.update(extra)
    sidecar["atlas_view"] = build_atlas_view(
        sidecar=sidecar,
        cited_card_ids=cited_card_ids,
        pivot_year=pivot_year,
        ref_year=ref_year,
    )
    return sidecar


def _write_trace(
    result: HeadResult,
    *,
    question: str,
    assistant_turns: Sequence[dict[str, Any]],
    trace_dir: Path,
) -> Path:
    """Write the run's JSONL trace: meta, assistant turns, tool calls, final."""
    trace_dir.mkdir(parents=True, exist_ok=True)
    path = trace_dir / f"{result.trace_id}.jsonl"
    lines: list[dict[str, Any]] = [
        {
            "record": "meta",
            "trace_id": result.trace_id,
            "head": result.head,
            "question": question,
            "provider": result.provider,
            "model": result.model,
            "corpus_manifest_hash": result.corpus_manifest_hash,
            "context_assembler": result.context_assembler,
            "context_provenance": result.context_provenance,
            "sidecar_keys": sorted(result.sidecar),
        }
    ]
    lines.extend({"record": "assistant", **turn} for turn in assistant_turns)
    lines.extend(
        {"record": "tool_call", **record.model_dump(mode="json")}
        for record in result.trace
    )
    lines.append(
        {
            "record": "final",
            "text": result.text,
            "cited_card_ids": result.cited_card_ids,
            "turn_count": result.turn_count,
            "stop_reason": result.stop_reason,
            # Full sidecar values (not just the key names in meta): the §17
            # disclosure levels and Atlas replay render from the trace file
            # alone, so atlas_view / inline_citations / ontological_path must
            # survive into the JSONL.
            "sidecar": result.sidecar,
        }
    )
    with path.open("w", encoding="utf-8") as handle:
        for line in lines:
            handle.write(json.dumps(line, ensure_ascii=False, default=str) + "\n")
    return path


__all__ = [
    "HeadResult",
    "ToolCallRecord",
    "TrunkError",
    "ask",
    "build_system_prompt",  # re-exported from .context for convenience
]
