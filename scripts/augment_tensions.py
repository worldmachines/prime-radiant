"""Batch-augment existing Machine Cards with a ``## Tensions`` section.

WS-C (`docs/PLAN_TRUNK_AND_HEADS.md` §5, decision B): every card's
``description`` should end with a ``## Tensions`` section in a fixed,
leniently-parseable format so the (not-yet-built) WS1 tension miner can
pick it up. New cards get the section at authoring time
(`phase-1-TODO-cards/prompts/card-authoring-guide.md` §B.14); this script
back-fills the 255 cards authored before that requirement landed.

For each card YAML in ``data/01_raw/cards/`` whose ``description`` does not
already carry a ``## Tensions`` heading:

1. Build a prompt from the full card content asking the model to emit ONLY
   the ``## Tensions`` section (2-4 items grounded in the card's own
   couplings / state variables).
2. Call Gemma via ``prime_radiant.cf_workers.chat_with_tools`` in plain-chat
   mode (no tool schemas).
3. Validate the response against a lenient regex check (heading present,
   >=1 item with a `kind:` from the closed enum and a non-empty `claim:`).
   On failure, retry once with the validation error appended to the prompt;
   on a second failure, log-and-skip the card (nothing is written).
4. Splice the validated section onto the end of ``description`` via a
   byte-preserving text edit (the rest of the file — every other field,
   every comment, the original description text — is untouched), round-trip
   the result through the Pydantic ``Machine`` model, and write it back.

Usage::

    uv run python scripts/augment_tensions.py --dry-run          # preview, write nothing
    uv run python scripts/augment_tensions.py --limit 10          # first 10 cards needing it
    uv run python scripts/augment_tensions.py                     # full live run (needs .env)

Idempotent: cards that already carry ``## Tensions`` are skipped, so a
partial or interrupted run can simply be re-invoked (natural resume).
"""

from __future__ import annotations

import argparse
import re
import sys
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import yaml
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential_jitter,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from prime_radiant import Machine, MachineCardWarning  # noqa: E402
from prime_radiant.cf_workers import (  # noqa: E402
    CFAPIError,
    CFRetryableError,
    chat_with_tools,
)

CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"

# --------------------------------------------------------------------------- #
# Format spec (docs/PLAN_TRUNK_AND_HEADS.md §5 / card-authoring-guide.md §B.14) #
# --------------------------------------------------------------------------- #

TENSION_KINDS: tuple[str, ...] = (
    "zombie_load_bearing",
    "telos_flow_contradiction",
    "coupling_divergence",
    "legitimacy_debt",
    "heretic_incubation",
)
TENSION_PHASES: tuple[str, ...] = ("latent", "loading", "rupturing", "resolved")

HEADING_RE = re.compile(r"##\s*Tensions\b", re.IGNORECASE)
_KIND_ALTERNATION = "|".join(TENSION_KINDS)
ITEM_KIND_RE = re.compile(r"kind:\s*(" + _KIND_ALTERNATION + r")\b", re.IGNORECASE)
# Same-line only: `[ \t]*` (not `\s*`) so an empty "claim: " followed by a
# newline into the next bullet's "- kind:" doesn't get misread as content.
CLAIM_RE = re.compile(r"claim:[ \t]*(\S[^\n]*)", re.IGNORECASE)

FORMAT_SPEC = """## Tensions
- kind: zombie_load_bearing | telos_flow_contradiction | coupling_divergence |
        legitimacy_debt | heretic_incubation
  counterparty: <card_id, or free text if the counterparty has no card yet>
  claim: <one sentence stating the contradiction>
  rupture_signal: <observable that would indicate the tension loading or resolving>
  phase: latent | loading | rupturing | resolved"""

SYSTEM_PROMPT = (
    "You are a card-augmentation agent for Prime Radiant, a civilizational-machinery "
    "simulator (three world-machine eras: Modernity/MM, Divergence/DM, Liveness/LM). "
    "You are given one existing Machine Card's full YAML. Your ONLY job is to emit a "
    "'## Tensions' section — a short list of contradictions the card's own couplings, "
    "cross-era couplings, or state-variable trajectory already imply. You do not "
    "invent facts about the machine; you surface tensions already latent in what the "
    "card states."
)

TENSIONS_PROMPT_TEMPLATE = """Read the Machine Card below (id: {card_id}) and emit ONLY its
"## Tensions" section, nothing else — no preamble, no closing remarks, no markdown
fences around the whole answer.

Format (copy this structure exactly; `kind` and `phase` are closed enums):

{format_spec}

Rules:
- Emit 2 to 4 tensions, each grounded in something the card actually states — a real
  coupling, cross_era_coupling, state_variable, or a claim in the description. Do not
  invent a counterparty or a claim the card gives no basis for.
- `kind` must be exactly one of: {kinds}.
- `counterparty` should be an on-disk card id mentioned in this card's couplings when
  one applies (e.g. a `target_id` value already on the card); free text is fine if the
  counterparty has no card yet. Never invent an id that looks like a card id but isn't
  grounded in anything on this card.
- `claim` is one sentence stating the contradiction.
- `rupture_signal` MUST be an observable — something checkable against the historical
  or current record — not a mood, a vibe, or a vague trend statement.
- `phase` is your best-effort read of where the tension sits now (as of the card's most
  recent snapshot), not a prediction.

Card YAML:
---
{card_text}
---

Emit only the "## Tensions" section now.
"""


def build_prompt(card_id: str, card_text: str) -> str:
    """Construct the user-turn prompt for one card's Tensions-section request."""
    return TENSIONS_PROMPT_TEMPLATE.format(
        card_id=card_id,
        format_spec=FORMAT_SPEC,
        kinds=", ".join(TENSION_KINDS),
        card_text=card_text,
    )


# --------------------------------------------------------------------------- #
# Heading detection + response validation                                     #
# --------------------------------------------------------------------------- #


def has_tensions_heading(description: str) -> bool:
    """True if ``description`` already carries a ``## Tensions`` heading."""
    return bool(HEADING_RE.search(description or ""))


@dataclass
class TensionsValidationResult:
    ok: bool
    error: str | None = None
    item_count: int = 0


def validate_tensions_response(text: str) -> TensionsValidationResult:
    """Lenient format check (card-authoring-guide.md §B.14 / plan §5).

    Minimum bar: the ``## Tensions`` heading is present, and at least one
    item has both a `kind:` drawn from the closed enum and a non-empty
    `claim:`. This intentionally does not require every optional field
    (`counterparty`, `rupture_signal`, `phase`) to be present on every item
    — the WS1 miner parses leniently, and a low bar here keeps the batch
    pass from thrashing on near-miss model output.
    """
    if not text or not text.strip():
        return TensionsValidationResult(False, "empty response")
    if not HEADING_RE.search(text):
        return TensionsValidationResult(False, "missing '## Tensions' heading")

    kind_matches = list(ITEM_KIND_RE.finditer(text))
    if not kind_matches:
        return TensionsValidationResult(
            False, "no item with a 'kind:' value from the closed enum"
        )

    valid_items = 0
    for i, m in enumerate(kind_matches):
        start = m.end()
        end = kind_matches[i + 1].start() if i + 1 < len(kind_matches) else len(text)
        chunk = text[start:end]
        claim_m = CLAIM_RE.search(chunk)
        if claim_m and claim_m.group(1).strip():
            valid_items += 1

    if valid_items == 0:
        return TensionsValidationResult(
            False, "no item has both a valid 'kind:' and a non-empty 'claim:'"
        )

    # Placeholder counterparties: the model sometimes parrots the format
    # spec's own words ("free text", "<card_id ...>") instead of naming the
    # counterparty. Observed in 44/255 cards on the 2026-08-08 batch run.
    placeholder = re.search(
        r"counterparty:\s*(free text|<[^>\n]*>|card_id[^\n]*)\s*$",
        text,
        re.MULTILINE | re.IGNORECASE,
    )
    # A '|' in kind/phase means the enum menu was copied instead of resolved
    # (e.g. "kind: telos_flow_contradiction |") — observed in 17/255 cards.
    if placeholder is None:
        placeholder = re.search(
            r"((?:kind|phase):[^\n]*\|)", text
        )
    if placeholder:
        offending = placeholder.group(1) or placeholder.group(0)
        return TensionsValidationResult(
            False,
            f"unresolved placeholder ({offending!r}) — pick ONE value per "
            "field (no '|' menus, no 'free text' literals); counterparty is "
            "an on-disk card id or a short free-text NAME",
        )
    return TensionsValidationResult(True, item_count=valid_items)


def _normalize_tensions_block(response: str) -> str:
    """Trim a raw model response down to a clean ``## Tensions...`` block.

    Drops any preamble before the heading (models sometimes ignore the "no
    preamble" instruction), normalizes the heading's exact spelling, strips
    trailing whitespace per line, and drops trailing blank lines.
    """
    m = HEADING_RE.search(response)
    text = response[m.start() :] if m else response.strip()
    text = HEADING_RE.sub("## Tensions", text, count=1)
    lines = [ln.rstrip() for ln in text.split("\n")]
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# Model call (the injectable seam)                                            #
# --------------------------------------------------------------------------- #


def _reject_tool_call(call: dict) -> dict:
    # chat_with_tools requires an on_tool_call callback even with zero tool
    # schemas; it should never actually be invoked in plain-chat mode.
    raise RuntimeError(f"unexpected tool call in plain-chat mode: {call!r}")


def default_model_call(card_id: str, prompt: str, *, retry_note: str | None = None) -> str:
    """Default model call: Gemma via CF Workers AI, plain chat (no tools).

    ``retry_note``, when set, is the validation error from a prior attempt;
    it is appended to the user turn so the model can self-correct.
    """
    user_content = prompt
    if retry_note:
        user_content += (
            "\n\nYour previous response was rejected for this reason: "
            f"{retry_note}\nRe-emit ONLY a corrected '## Tensions' section."
        )
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]
    result = chat_with_tools(
        messages=messages,
        tool_schemas=[],
        on_tool_call=_reject_tool_call,
        max_turns=1,
        # Gemma 4 spends completion budget in its reasoning channel before
        # emitting content; at the 2048 default it regularly hits
        # finish_reason=length with empty content on full-card prompts.
        max_tokens=6144,
    )
    return (result.get("final_message") or "").strip()


ModelCall = Callable[..., str]


@retry(
    retry=retry_if_exception_type(CFRetryableError),
    stop=stop_after_attempt(3),
    wait=wait_exponential_jitter(initial=1.0, max=20.0, jitter=1.0),
    reraise=True,
)
def _call_model_with_backoff(
    model_call: ModelCall, card_id: str, prompt: str, *, retry_note: str | None = None
) -> str:
    """Extra outer retry layer around ``model_call``.

    ``chat_with_tools`` -> ``cf_workers._post_with_retry`` already retries
    transient CF errors internally; this wraps the whole per-card call one
    more time so a longer CF outage doesn't fail the batch outright. Reuses
    ``cf_workers``'s own exception types rather than inventing new ones.
    """
    return model_call(card_id, prompt, retry_note=retry_note)


# --------------------------------------------------------------------------- #
# Byte-preserving splice into the raw YAML text                               #
# --------------------------------------------------------------------------- #

_BLOCK_HEADER_RE = re.compile(r"^\s*([>|][+-]?\d*)\s*$")


def _find_description_span(lines: list[str]) -> tuple[int, int]:
    """Return ``(description_line_idx, boundary_idx)``.

    ``boundary_idx`` is the index of the first line after the description
    line that starts at column 0 with a non-whitespace character (i.e. the
    next top-level key, or a column-0 comment) — every card in this corpus
    indents all block-scalar / nested content, so a column-0, non-blank line
    unambiguously ends the description field's source span.
    """
    desc_idx = None
    for i, line in enumerate(lines):
        if line.startswith("description:"):
            desc_idx = i
            break
    if desc_idx is None:
        raise ValueError("no top-level 'description:' field found")

    boundary_idx = len(lines)
    for j in range(desc_idx + 1, len(lines)):
        if lines[j] and not lines[j][0].isspace():
            boundary_idx = j
            break
    return desc_idx, boundary_idx


def splice_tensions_into_description(
    raw_text: str, tensions_block: str, original_description: str
) -> str:
    """Append ``tensions_block`` to the card's ``description`` field.

    Two cases, chosen per the field's existing scalar style:

    * **Block scalar** (``>-``, ``>``, ``|-``, ``|`` — the style used by 240
      of the 255 cards on disk): every existing line is left byte-for-byte
      untouched. The new section is appended as additional lines indented
      *more* than the block's base indentation. YAML folded/literal-block
      folding treats more-indented lines as literal (line breaks preserved,
      not folded to spaces), so this reliably produces a parsed value with
      real line breaks between "## Tensions", each "- kind: ...", and each
      of its sub-fields — without touching a single pre-existing line.
    * **Fallback** (quoted / plain scalars — 15 of 255 cards): the field is
      re-rendered as a literal block (``description: |-``) built from the
      already-parsed ``original_description`` string plus the new section.
      This changes that one field's source *style* but not its semantic
      content (verified by the caller's Pydantic round-trip); every other
      field, comment, and blank line in the file is untouched either way.
    """
    lines = raw_text.split("\n")
    desc_idx, boundary_idx = _find_description_span(lines)

    header_rest = lines[desc_idx][len("description:") :]
    header_match = _BLOCK_HEADER_RE.match(header_rest)
    body_lines = lines[desc_idx + 1 : boundary_idx]

    indent = None
    if header_match:
        for bl in body_lines:
            if bl.strip():
                indent = len(bl) - len(bl.lstrip(" "))
                break

    if indent is not None:
        # --- Case 1: byte-preserving append inside the existing block scalar.
        last_nonblank = -1
        for k, bl in enumerate(body_lines):
            if bl.strip():
                last_nonblank = k
        head = body_lines[: last_nonblank + 1]
        trailing = body_lines[last_nonblank + 1 :]
        pad = " " * (indent + 2)
        tension_lines = [
            (pad + ln if ln.strip() else "") for ln in tensions_block.split("\n")
        ]
        new_body = head + [""] + tension_lines + trailing
        new_lines = lines[: desc_idx + 1] + new_body + lines[boundary_idx:]
    else:
        # --- Case 2: fallback — reformat only the description field.
        new_value = original_description.rstrip("\n") + "\n\n" + tensions_block
        pad = "  "
        value_lines = [(pad + ln if ln.strip() else "") for ln in new_value.split("\n")]
        new_lines = (
            lines[:desc_idx] + ["description: |-"] + value_lines + lines[boundary_idx:]
        )

    return "\n".join(new_lines)


# --------------------------------------------------------------------------- #
# Per-card orchestration                                                      #
# --------------------------------------------------------------------------- #


@dataclass
class AugmentOutcome:
    card_id: str
    path: Path
    status: str
    detail: str = ""


def augment_card(
    path: Path,
    *,
    model_call: ModelCall = default_model_call,
    dry_run: bool = False,
) -> AugmentOutcome:
    """Augment one card file in place (unless ``dry_run``).

    Returns an :class:`AugmentOutcome` describing what happened; never
    raises for expected failure modes (parse error, model error, validation
    failure, schema-invalid result) — those are reported via ``status`` so
    the batch loop can log-and-continue.
    """
    raw_text = path.read_text(encoding="utf-8")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", MachineCardWarning)
            card_dict = yaml.safe_load(raw_text)
    except yaml.YAMLError as e:
        return AugmentOutcome(path.stem, path, "skip-parse-fail", str(e))

    if not isinstance(card_dict, dict):
        return AugmentOutcome(path.stem, path, "skip-parse-fail", "YAML root is not a mapping")

    card_id = card_dict.get("id", path.stem)
    description = card_dict.get("description") or ""

    if has_tensions_heading(description):
        return AugmentOutcome(card_id, path, "skipped-has-heading")

    prompt = build_prompt(card_id, raw_text)

    tensions_block: str | None = None
    last_error: str | None = None
    item_count = 0
    for attempt in range(2):  # first try + one retry-with-error-appended
        retry_note = last_error if attempt == 1 else None
        try:
            response = _call_model_with_backoff(
                model_call, card_id, prompt, retry_note=retry_note
            )
        except (CFAPIError, CFRetryableError) as e:
            return AugmentOutcome(card_id, path, "skip-model-error", str(e))

        result = validate_tensions_response(response)
        if result.ok:
            tensions_block = _normalize_tensions_block(response)
            item_count = result.item_count
            break
        last_error = result.error

    if tensions_block is None:
        return AugmentOutcome(
            card_id, path, "skip-validation-fail", last_error or "unknown validation failure"
        )

    new_raw_text = splice_tensions_into_description(raw_text, tensions_block, description)

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", MachineCardWarning)
            new_dict = yaml.safe_load(new_raw_text)
            Machine(**new_dict)
    except Exception as e:  # noqa: BLE001 — any schema/YAML failure is a skip, not a crash
        return AugmentOutcome(card_id, path, "skip-schema-invalid", str(e))

    if dry_run:
        return AugmentOutcome(card_id, path, "dry-run", f"{item_count} tension(s)")

    path.write_text(new_raw_text, encoding="utf-8")
    return AugmentOutcome(card_id, path, "written", f"{item_count} tension(s)")


# --------------------------------------------------------------------------- #
# CLI                                                                          #
# --------------------------------------------------------------------------- #


def iter_card_paths(cards_dir: Path) -> list[Path]:
    return sorted(cards_dir.glob("*.yaml"))


def hash_shard(name: str, total: int) -> int:
    """Stable shard index for ``name`` (md5, not ``hash()`` — PYTHONHASHSEED)."""
    import hashlib

    return int(hashlib.md5(name.encode()).hexdigest(), 16) % total


def run(
    cards_dir: Path = CARDS_DIR,
    *,
    dry_run: bool = False,
    limit: int | None = None,
    shard: tuple[int, int] | None = None,
    model_call: ModelCall = default_model_call,
) -> list[AugmentOutcome]:
    outcomes: list[AugmentOutcome] = []
    processed = 0
    paths = iter_card_paths(cards_dir)
    if shard is not None:
        index, total = shard
        # Deterministic filename-based sharding so N concurrent processes
        # each own a disjoint subset — no two workers ever touch one file.
        paths = [p for p in paths if hash_shard(p.name, total) == index]
    for path in paths:
        if limit is not None and processed >= limit:
            break
        outcome = augment_card(path, model_call=model_call, dry_run=dry_run)
        outcomes.append(outcome)
        if outcome.status != "skipped-has-heading":
            processed += 1
        print(f"[{outcome.status}] {outcome.card_id} — {outcome.detail}".rstrip(" —"))

    counts: dict[str, int] = {}
    for o in outcomes:
        counts[o.status] = counts.get(o.status, 0) + 1
    summary = ", ".join(f"{k}={v}" for k, v in sorted(counts.items()))
    print(f"\ndone. {len(outcomes)} card(s) scanned. {summary}")
    return outcomes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run", action="store_true", help="print what would change; write nothing"
    )
    parser.add_argument(
        "--limit", type=int, default=None, help="only process the first N cards needing it"
    )
    parser.add_argument(
        "--cards-dir",
        type=Path,
        default=CARDS_DIR,
        help="override the cards directory (default: data/01_raw/cards)",
    )
    parser.add_argument(
        "--shard",
        type=str,
        default=None,
        metavar="I/N",
        help="process only the I-th of N filename-hash shards (e.g. 0/4) — "
        "lets N concurrent workers cover disjoint card subsets",
    )
    args = parser.parse_args()
    shard = None
    if args.shard:
        index_s, total_s = args.shard.split("/", 1)
        shard = (int(index_s), int(total_s))
    run(args.cards_dir, dry_run=args.dry_run, limit=args.limit, shard=shard)


if __name__ == "__main__":
    main()
