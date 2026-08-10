"""``python -m prime_radiant ask "…"`` — the trunk's command line.

Plan §4: *CLI: ``uv run python -m prime_radiant ask "…" --head query``.*
Prints the answer plus its citations and writes the run's trace JSONL under
``data/08_reporting/traces/``.

``--dry-run`` swaps in a scripted :class:`~prime_radiant.reasoning.adapter.FakeAdapter`
that queries the corpus and cites one card without any provider call — an
offline check that prompt assembly, dispatch, citation extraction and trace
writing are wired end to end. The live path (Gemma via CF Workers AI) needs
``CLOUDFLARE_ACCOUNT_ID`` + ``CF_AI_TOKEN`` in ``.env``.
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Sequence

from ..divergence.register import RegisterError
from ..reasoning.adapter import (
    AssistantTurn,
    FakeAdapter,
    ReasoningAdapter,
    build_adapter,
    final_turn,
    tool_turn,
)
from . import config as trunk_config
from .api import HeadResult, TrunkError, ask
from .heads import HEADS, IMPLEMENTED_HEADS
from .panel import lens_names


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m prime_radiant ask",
        description="Ask the Prime Radiant trunk a question through one of its heads.",
        epilog="heads: "
        + ", ".join(
            f"{name} ({'built' if spec.implemented else 'not built'})"
            for name, spec in HEADS.items()
        ),
    )
    parser.add_argument("question", help="the question, quoted")
    parser.add_argument(
        "--head",
        default="query",
        choices=sorted(HEADS),
        help=f"output head (default: query; built: {', '.join(IMPLEMENTED_HEADS)})",
    )
    parser.add_argument("--register", default=None, help="prophecy/story register")
    parser.add_argument(
        "--pivot-year", type=int, default=None, help="reason as of this year"
    )
    parser.add_argument("--hearer", default=None, help="who the output addresses")
    hindcast = parser.add_mutually_exclusive_group()
    hindcast.add_argument(
        "--hindcast",
        dest="hindcast",
        action="store_true",
        default=None,
        help="filter the context AND the query tools to what had begun by "
        "--pivot-year (default: on for the prediction head, off elsewhere)",
    )
    hindcast.add_argument(
        "--no-hindcast",
        dest="hindcast",
        action="store_false",
        help="show the whole corpus even with a pivot year set",
    )
    parser.add_argument(
        "--panel",
        default=None,
        help="comma-separated lens names — runs the head once per lens and "
        "answers with where they diverge (WS6; lenses: "
        + ", ".join(lens_names())
        + ")",
    )
    parser.add_argument(
        "--lens",
        default=None,
        help="run a single leg under one lens (WS6) instead of a whole panel",
    )
    parser.add_argument("--db", default=None, help="corpus DuckDB path override")
    parser.add_argument(
        "--grammar",
        default=None,
        help="WS7 ontological path grammar (prophecy head; default from "
        "conf/base/parameters.yml `prophecy.grammar`)",
    )
    parser.add_argument(
        "--brief",
        default=None,
        help="pin the prophecy head to one ledger brief id (default: the "
        "top-ranked brief of the pivot year's era)",
    )
    parser.add_argument(
        "--seal",
        action="store_true",
        help="seal the result into the Divergence Ledger (WS3). Off by "
        "default: the vault rule decides visibility, you decide sealing.",
    )
    parser.add_argument("--entry-id", default=None, help="ledger entry id (with --seal)")
    parser.add_argument(
        "--review-date", default=None, help="ISO review date (with --seal)"
    )
    parser.add_argument(
        "--registry", default=None, help="registry path override (with --seal)"
    )
    parser.add_argument(
        "--max-turns", type=int, default=None, help="cap on reasoning turns"
    )
    parser.add_argument("--trace-dir", default=None, help="where to write the trace JSONL")
    parser.add_argument("--provider", default=None, help="reasoning provider override")
    parser.add_argument("--model", default=None, help="reasoning model override")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="offline wiring check with a scripted adapter (no provider call)",
    )
    parser.add_argument(
        "--json", action="store_true", help="print the HeadResult as JSON"
    )
    return parser


def _dry_run_adapter(year: int) -> FakeAdapter:
    """A three-turn script: query the corpus, cite what it found, answer.

    Turn 2 and 3 are callables so they can read the tool response the trunk
    fed back — that is what makes the dry run a real end-to-end check rather
    than a fixed transcript.
    """

    def _first_card_id(messages: Sequence[dict[str, Any]]) -> str | None:
        for message in reversed(list(messages)):
            if message.get("role") != "tool":
                continue
            try:
                payload = json.loads(message.get("content") or "{}")
            except json.JSONDecodeError:
                continue
            result = payload.get("result")
            if isinstance(result, list) and result:
                first = result[0]
                if isinstance(first, dict) and first.get("id"):
                    return str(first["id"])
        return None

    def cite_turn(messages: Sequence[dict[str, Any]]) -> AssistantTurn:
        card_id = _first_card_id(messages)
        if card_id is None:
            return final_turn(
                f"[dry run] No cards are active at {year} in this corpus, so there "
                "was nothing to cite. Tool dispatch and trace writing still ran."
            )
        return tool_turn("cite_machine", {"id": card_id, "year": year})

    def answer_turn(messages: Sequence[dict[str, Any]]) -> AssistantTurn:
        card_id = _first_card_id(messages) or "(none)"
        return final_turn(
            f"[dry run] Wiring check passed: the loop queried cards_active_at("
            f"{year}), cited {card_id}, and reached a final turn without calling "
            "any model provider. Run without --dry-run for a real answer."
        )

    return FakeAdapter([tool_turn("cards_active_at", {"year": year}), cite_turn, answer_turn])


def _resolve_adapter(args: argparse.Namespace) -> ReasoningAdapter | None:
    if args.dry_run:
        return _dry_run_adapter(args.pivot_year or trunk_config.ref_year())
    if args.provider or args.model:
        cfg = trunk_config.reasoning_config()
        return build_adapter(
            provider=args.provider or str(cfg["provider"]),
            model=args.model or str(cfg["model"]),
            max_tokens=int(cfg["max_tokens"]),
        )
    return None  # ask() resolves from conf/base/parameters.yml


def _prophecy_lines(result: HeadResult) -> list[str]:
    """The §15 numbers a reader needs beside a prophecy, or nothing."""
    sidecar = result.sidecar
    publication = sidecar.get("publication")
    if not isinstance(publication, dict):
        return []
    triggers = sidecar.get("trigger_conditions") or []
    lines = [
        f"register: {sidecar.get('register')} ({sidecar.get('register_source')})"
        + (f"  brief: {(sidecar.get('brief') or {}).get('id')}" if sidecar.get("brief") else ""),
        f"armed fraction: {publication.get('armed_fraction')} "
        f"(threshold {publication.get('publish_threshold')}) — "
        + ("PUBLISHED" if publication.get("published") else "VAULTED / watchlist"),
        f"triggers: {len(triggers)} "
        f"({sum(1 for t in triggers if t.get('vouched'))} vouched, "
        f"{len(sidecar.get('claimed_not_vouched') or [])} claimed-not-vouched)",
    ]
    precision = sidecar.get("precision") or {}
    if precision and not precision.get("precisely_wrong", True):
        lines.append(f"precision: {'; '.join(precision.get('failures') or [])}")
    for trigger in triggers:
        mark = "●" if trigger.get("currently_armed") else ("○" if trigger.get("vouched") else "?")
        lines.append(f"  {mark} {trigger.get('signal')}")
    seal = sidecar.get("divergence_seal")
    if seal:
        lines.append(
            f"sealed: seq={seal.get('seq')} {seal.get('entry_id')} "
            f"status={seal.get('status')} review={seal.get('review_date')}"
        )
    if sidecar.get("atlas_view"):
        lines.append(f"atlas: {sidecar['atlas_view']}")
    return lines


def _prediction_lines(result: HeadResult) -> list[str]:
    """The numbers a reader needs beside a forecast, or nothing."""
    sidecar = result.sidecar
    horizon = sidecar.get("horizon")
    if not isinstance(horizon, dict) or sidecar.get("shape") != "dated":
        return []
    probability = sidecar.get("probability") or {}
    band = horizon.get("band")
    lines = [
        f"claim: {sidecar.get('claim') or '— none stated'}",
        "horizon: "
        + (str(horizon.get("year")) if horizon.get("year") is not None else "—")
        + (f" (band {band[0]}–{band[1]})" if band else "")
        + f"  [{horizon.get('source')}]",
        "probability: "
        + (
            f"{probability.get('value'):.2f}"
            if probability.get("value") is not None
            else "— none stated"
        ),
        f"discriminator: {sidecar.get('discriminator') or '— none stated'}",
    ]
    signals = sidecar.get("signals") or []
    lines.append(
        f"signals: {len(signals)} "
        f"({sum(1 for s in signals if s.get('vouched'))} vouched, "
        f"{len(sidecar.get('claimed_not_vouched') or [])} claimed-not-vouched)"
    )
    mechanism = sidecar.get("mechanism") or {}
    if mechanism.get("chain"):
        lines.append(
            f"mechanism: {mechanism.get('pathway') or 'unnamed pathway'} — "
            + " → ".join(str(c) for c in mechanism["chain"][:6])
            + f"  (grounded {mechanism.get('grounded_fraction')})"
        )
    check = sidecar.get("falsifiability") or {}
    if check and not check.get("falsifiable", True):
        lines.append("falsifiability: " + "; ".join(check.get("failures") or []))
    for risk in check.get("hard_fail_risks") or ():
        lines.append(f"rubric risk: {risk}")
    return lines


def _panel_lines(result: HeadResult) -> list[str]:
    """The branch map beside a panel answer, or nothing (WS6, plan §11)."""
    block = result.sidecar.get("panel")
    if not isinstance(block, dict):
        return []
    faith = block.get("faithfulness") or {}
    cost = block.get("cost") or {}
    lines = [
        "panel: " + ", ".join(lens["key"] for lens in block.get("lenses") or ()),
        f"cost: {cost.get('lens_runs', '?')} lens runs + 1 synthesis "
        f"({cost.get('model_calls', '?')} model calls)",
    ]
    for failure in block.get("failed_lenses") or ():
        lines.append(f"  ! {failure.get('lens')} failed: {failure.get('error')}")
    for point in block.get("consensus") or ():
        mark = "=" if point.get("attribution") == "supported" else "~"
        lines.append(f"  {mark} {point.get('point')}")
    for branch in block.get("branches") or ():
        lines.append(f"  ⑂ {branch.get('question_point')}")
        for position in branch.get("positions") or ():
            mark = {"quoted": "“", "paraphrase": "·"}.get(
                position.get("attribution"), "?"
            )
            lines.append(
                f"      {mark} {position.get('lens')}: {position.get('claim')}"
            )
        if branch.get("discriminator"):
            lines.append(f"      → discriminator: {branch['discriminator']}")
    lines.append(
        f"faithfulness: {faith.get('quoted', 0)} quoted / "
        f"{faith.get('paraphrase', 0)} paraphrased / "
        f"{faith.get('misattributed', 0)} misattributed / "
        f"{faith.get('unattributable', 0)} unattributable "
        f"of {faith.get('positions', 0)} positions"
    )
    if (block.get("synthesis") or {}).get("parse_error"):
        lines.append(f"synthesis: {block['synthesis']['parse_error']}")
    return lines


def _hindcast_lines(result: HeadResult) -> list[str]:
    """What the pivot-year filter withheld from this run, if it ran."""
    block = result.sidecar.get("hindcast")
    if not isinstance(block, dict):
        return []
    redaction = block.get("tool_redaction") or {}
    line = (
        f"hindcast: pivot {block.get('pivot_year')} — "
        f"{block.get('cards_visible', '?')} cards visible, "
        f"{block.get('cards_dropped', '?')} withheld from the index"
    )
    if redaction:
        line += (
            f"; tools: {redaction.get('records_dropped', 0)} rows dropped, "
            f"{redaction.get('payloads_redacted', 0)} payloads redacted"
        )
    return [line]


def render(result: HeadResult) -> str:
    """Human-readable rendering of a head result."""
    lines = [result.text.strip(), ""]
    lines.extend(_panel_lines(result))
    lines.extend(_prophecy_lines(result))
    lines.extend(_prediction_lines(result))
    lines.extend(_hindcast_lines(result))
    if result.cited_card_ids:
        lines.append(f"Citations ({len(result.cited_card_ids)}):")
        lines.extend(f"  - {card_id}" for card_id in result.cited_card_ids)
    else:
        lines.append("Citations: none — this answer is uncited (trunk invariant 2).")
    lines.append("")
    lines.append(
        f"head={result.head} turns={result.turn_count} "
        f"tool_calls={len(result.trace)} stop={result.stop_reason} "
        f"model={result.provider}:{result.model}"
    )
    if result.trace_path:
        lines.append(f"trace: {result.trace_path}")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ``ask`` subcommand. Returns a process exit code."""
    args = build_parser().parse_args(list(argv) if argv is not None else None)
    panel = [p.strip() for p in args.panel.split(",") if p.strip()] if args.panel else None

    assembler = None
    if args.head == "prophecy" and (args.grammar or args.brief):
        from .prophecy import default_context_assembler

        assembler = default_context_assembler(grammar=args.grammar, brief_id=args.brief)
    elif args.grammar:
        # Any other head takes a bare path packer — §16.3 makes "which grammar
        # reads best" an empirical question, so every head must be walkable.
        from ..ontology import PathContextAssembler

        assembler = PathContextAssembler(args.grammar)

    seal_options = {
        key: value
        for key, value in (
            ("entry_id", args.entry_id),
            ("review_date", args.review_date),
            ("registry_path", args.registry),
        )
        if value
    }

    try:
        result = ask(
            args.question,
            head=args.head,
            register=args.register,
            pivot_year=args.pivot_year,
            hearer=args.hearer,
            panel=panel,
            lens=args.lens,
            adapter=_resolve_adapter(args),
            db_path=args.db,
            context_assembler=assembler,
            hindcast=args.hindcast,
            max_turns=args.max_turns,
            trace_dir=args.trace_dir,
            seal=args.seal,
            seal_options=seal_options,
        )
    except NotImplementedError as exc:
        print(f"not built yet: {exc}", file=sys.stderr)
        return 3
    except TrunkError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except RegisterError as exc:
        # The run succeeded; only the seal was refused (duplicate id/content).
        print(f"seal refused: {exc}", file=sys.stderr)
        return 4

    if args.json:
        print(json.dumps(result.model_dump(mode="json"), indent=2, ensure_ascii=False))
    else:
        print(render(result))
    return 0


__all__ = ["build_parser", "main", "render"]
