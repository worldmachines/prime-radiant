"""Gemma-driven, schema-validated Machine Card generator (Phase 1 authoring).

Pilot for replacing the Claude Sonnet bulk-authoring pass with
`@cf/google/gemma-4-26b-a4b-it` via Cloudflare Workers AI, so the remaining
~245 of the 500 Phase-1 cards can be authored without an Anthropic key.

Why STAGED generation and not one-shot
--------------------------------------
Measured on the corpus this generator has to match: an authored card is
617-1232 lines / ~9,100 tokens (e.g. `mali-empire-mansa-musa-1312.yaml`,
753 lines). The Cloudflare completion budget the project settled on is
`max_tokens=6144` (raised from 2048 because Gemma 4 spends budget in its
reasoning channel before emitting content -- see
`scripts/augment_tensions.py`). A full card therefore **cannot** be emitted
in one completion, and pushing `max_tokens` to 16384 does not fix the real
problem: a single 9k-token span of strictly-typed YAML, with 55 closed enums
and a 56-name state-variable registry, is where a 26B-class model's enum
discipline degrades.

So the card is generated in five stages, each a small, independently
validated YAML fragment keyed by top-level field, then merged and validated
as a whole:

  1. ``core``        identity, Bryant primitives, era/phase, temporal, indices
  2. ``flows``       inputs / outputs (Throughput)
  3. ``couplings``   couplings / cross_era_couplings
  4. ``state``       state_variables
  5. ``description`` description prose + the ``## Tensions`` section (B.14)

Each stage carries only the schema surface it needs (its own enums, its own
slice of the exemplar card as a format template), which keeps every prompt
well inside context and every completion well inside the token budget. The
``description`` stage runs last and is shown the assembled card, so the prose
and the Tensions section are grounded in couplings/state variables that
already exist rather than invented alongside them.

Validation gates, in order, per stage and then per card, each with
retry-with-error-feedback (max 2 retries per stage):

  G1  YAML parses
  G2  only the stage's own top-level keys are present (schema is
      ``extra="forbid"``; an invented key is a hard failure, so catching it
      per-stage gives a much better retry message than a merged-card error)
  G3  every sub-model in the fragment validates (Throughput, Coupling,
      CrossEraCoupling, StateVariable, SourceCitation) -- this is where
      invented enum values (P15 commodity / P29 coupling-kind) are caught
  G4  merged card validates as ``Machine(**d)``
  G5  project cross-card rules (`validators.validate_card_collection`) pass
      against the full on-disk collection
  G6  coupling / cross-era targets resolve to real on-disk card ids, and
      cross-era targets are genuinely in a different era (§12.1.6)
  G7  ``## Tensions`` present and parseable per §B.14

Usage::

    uv run python scripts/generate_cards.py --list-seeds
    uv run python scripts/generate_cards.py --seed songhai-empire-askia-1493 --dry-run
    uv run python scripts/generate_cards.py --seed songhai-empire-askia-1493
    uv run python scripts/generate_cards.py --all            # every pending seed

Never overwrites an existing card file: a seed whose target path already
exists is skipped, so an interrupted run resumes naturally.
"""

from __future__ import annotations

import argparse
import re
import sys
import time
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, Optional

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from prime_radiant import Machine, MachineCardWarning  # noqa: E402
from prime_radiant.cf_workers import (  # noqa: E402
    CFAPIError,
    CFRetryableError,
    chat_with_tools,
)
from prime_radiant.schema import (  # noqa: E402
    CANONICAL_STATE_VARIABLE_NAMES,
    Coupling,
    CrossEraCoupling,
    InstanceRef,
    LandscapePressure,
    OrganizationalForm,
    SourceCitation,
    StateVariable,
    Throughput,
    ToolSetGeneration,
)
from prime_radiant.validators import (  # noqa: E402
    CrossCardValidationError,
    validate_card_collection,
)

CARDS_DIR = REPO_ROOT / "data" / "01_raw" / "cards"
DEFAULT_EXEMPLAR = CARDS_DIR / "mali-empire-mansa-musa-1312.yaml"
# Nearest-shape exemplar that already carries a `## Tensions` section (only
# 26 of 255 cards do at time of writing); used for the description stage.
DEFAULT_TENSIONS_EXEMPLAR = CARDS_DIR / "british-empire-state-machine-1815.yaml"

MAX_TOKENS = 6144
MAX_RETRIES_PER_STAGE = 2


# --------------------------------------------------------------------------- #
# Seeds                                                                       #
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Seed:
    """One seed concept to author.

    ``hint`` is deliberately limited to the one-line description the roster
    (`phase-1-TODO-cards/outputs/batch-3-plan.md` §1.7.a) gives a human or
    Sonnet author -- no extra facts are fed in, so the pilot measures the
    model's own historical knowledge rather than the prompt author's.
    """

    slug: str
    name: str
    era: str
    hint: str

    @property
    def card_id(self) -> str:
        return f"machine:{self.slug}"

    @property
    def path(self) -> Path:
        return CARDS_DIR / f"{self.slug}.yaml"


# Session 3.o roster: §1.7.a non-Western expansion, in plan order
# (batch-3-plan.md lines 398-416). All confirmed absent from disk.
SEEDS: tuple[Seed, ...] = (
    Seed("songhai-empire-askia-1493", "Songhai Empire (Askia Muhammad I)", "MM",
         "Songhai successor of Mali; Timbuktu-scholarship apex"),
    Seed("aksum-solomonic-ethiopia-1270", "Solomonic Ethiopia", "MM",
         "Solomonic dynasty + Ethiopian-Orthodox Tewahedo"),
    Seed("kingdom-of-kongo-1390", "Kingdom of Kongo", "MM",
         "Manikongo + Atlantic-slave-trade entanglement"),
    Seed("zulu-impi-mfecane-1816", "Zulu Kingdom (impi military reform)", "MM",
         "Shaka Zulu impi military reform; Mfecane diaspora"),
    Seed("aztec-mexica-tribute-1428", "Aztec Triple Alliance (Mexica tribute state)", "MM",
         "Aztec Triple Alliance; tribute-extraction motor"),
    Seed("vijayanagara-empire-1336", "Vijayanagara Empire", "MM",
         "South Indian Hindu empire; pre-Mughal counterweight"),
    Seed("khmer-angkor-temple-state-802", "Khmer Angkor hydraulic temple-state", "MM",
         "Khmer hydraulic temple-state; Angkor Wat"),
    Seed("srivijaya-maritime-thalassocracy-650", "Srivijaya maritime thalassocracy", "MM",
         "Sumatran maritime trade empire; Buddhist Nalanda link"),
    Seed("majapahit-maritime-1293", "Majapahit maritime empire", "MM",
         "Javanese maritime empire; successor to Srivijaya"),
    Seed("mamluk-egypt-bahri-1250", "Mamluk Sultanate (Bahri, Egypt/Levant)", "MM",
         "Mamluk Sultanate Egypt/Levant; slave-soldier elite"),
)


# --------------------------------------------------------------------------- #
# On-disk card catalog (anti-hallucination: coupling targets must be real)     #
# --------------------------------------------------------------------------- #

_ID_RE = re.compile(r"^id:\s*(\S+)\s*$", re.MULTILINE)
_PARENT_RE = re.compile(r"^parent_machine:\s*([A-Z]{2})\b", re.MULTILINE)
_TSTART_RE = re.compile(r"^t_active_start:\s*(-?\d+)\b", re.MULTILINE)


@dataclass
class CardCatalog:
    """Cheap id -> (era, t_active_start) index over the on-disk cards.

    Built by regex rather than a full YAML parse: parsing all 255 cards costs
    ~8s, and the coupling stage only needs ids, eras, and start years.
    """

    by_id: dict[str, str] = field(default_factory=dict)  # card_id -> era
    t_start: dict[str, int] = field(default_factory=dict)  # card_id -> year

    @classmethod
    def load(cls, cards_dir: Path = CARDS_DIR) -> "CardCatalog":
        by_id: dict[str, str] = {}
        t_start: dict[str, int] = {}
        for p in sorted(cards_dir.glob("*.yaml")):
            text = p.read_text(encoding="utf-8")
            m_id = _ID_RE.search(text)
            m_par = _PARENT_RE.search(text)
            if m_id and m_par:
                cid = m_id.group(1).strip("'\"")
                by_id[cid] = m_par.group(1)
                m_t = _TSTART_RE.search(text)
                if m_t:
                    t_start[cid] = int(m_t.group(1))
        return cls(by_id=by_id, t_start=t_start)

    def ids_for_era(self, era: str) -> list[str]:
        return sorted(k for k, v in self.by_id.items() if v == era)

    def era_of(self, card_id: str) -> Optional[str]:
        return self.by_id.get(card_id)

    def start_of(self, card_id: str) -> Optional[int]:
        return self.t_start.get(card_id)


# --------------------------------------------------------------------------- #
# Exemplar slicing — one format template per stage                            #
# --------------------------------------------------------------------------- #


def extract_top_level_blocks(raw_text: str, keys: Iterable[str]) -> str:
    """Return the source text of the given top-level YAML keys, in file order.

    A top-level key starts at column 0; its block runs until the next
    column-0 non-blank line. Comment lines immediately preceding a wanted key
    are included -- in this corpus they carry the authoring rationale
    (`# ---- 3.3 Bryant primitives ----`) that makes the slice readable as a
    template.
    """
    wanted = set(keys)
    lines = raw_text.split("\n")

    # Index every top-level key's span.
    starts: list[tuple[int, str]] = []
    for i, line in enumerate(lines):
        if line and not line[0].isspace() and not line.lstrip().startswith("#"):
            m = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):", line)
            if m:
                starts.append((i, m.group(1)))

    out: list[str] = []
    for n, (idx, key) in enumerate(starts):
        if key not in wanted:
            continue
        end = starts[n + 1][0] if n + 1 < len(starts) else len(lines)
        # Walk backwards over an immediately-preceding comment header.
        begin = idx
        j = idx - 1
        while j >= 0 and lines[j].lstrip().startswith("#"):
            begin = j
            j -= 1
        block = lines[begin:end]
        while block and not block[-1].strip():
            block.pop()
        out.append("\n".join(block))
    return "\n".join(out)


# --------------------------------------------------------------------------- #
# Stage definitions                                                           #
# --------------------------------------------------------------------------- #

CORE_KEYS = [
    "id", "name", "lifecycle_status", "class_card", "wave_source", "canon_flag",
    "schema_version", "sources", "confidence", "is_place", "is_path",
    "machine_type", "substrate", "plasticity", "has_interiority", "actant_type",
    "mode_set", "gravitational_weight", "parent_machine", "phase_in_parent",
    "world_machine_phase", "pace_layer", "regime", "machine_lifespan", "motor",
    "motor_secondary", "heavy_or_light", "landscape_pressure",
    "pressure_response", "transition_pathway", "geels_level",
    "tep_paradigm_primary", "tep_paradigm_secondary", "tep_paradigm_contested",
    "tep_phase", "tep_period", "kondratiev_wave", "kondratiev_phase",
    "secular_cycle_phase", "collapse_mode", "wallerstein_position_geographic",
    "wallerstein_position_functional", "dm_current", "artifact_type_in_2026",
    "t_emerge", "t_active_start", "t_active_end", "target",
    "successor_of", "preceded_by", "identity_lineage_id", "succession_type",
    "succession_date_range", "typology_break_pattern", "lineage_substrate",
    "class_parent_id", "delanda_territorialization", "delanda_coding",
    "black_box_depth", "purification_index", "double_click_error",
    "opp_strength", "proletarianization_risk", "dynamics_model",
]

# Optional richness blocks. Split out of `core` because including them there
# pushes the exemplar slice to ~5.8k tokens and the expected completion to the
# 6144 ceiling; as their own stage they fit comfortably, and because every one
# of them is schema-optional, a failure here degrades the card rather than
# killing it.
INSTANCE_KEYS = ["notable_instances", "organizational_history", "tool_set_generations"]

STAGE_KEYS: dict[str, list[str]] = {
    "core": CORE_KEYS,
    "flows": ["inputs", "outputs"],
    "couplings": ["couplings", "cross_era_couplings"],
    "state": ["state_variables"],
    "instances": INSTANCE_KEYS,
    "description": ["description"],
}

STAGE_ORDER = ["core", "flows", "couplings", "state", "instances", "description"]

# Stages whose failure degrades but does not abort the card.
OPTIONAL_STAGES = {"instances"}


# --------------------------------------------------------------------------- #
# Prompt fragments                                                            #
# --------------------------------------------------------------------------- #

SYSTEM_PROMPT = (
    "You are a Machine Card authoring agent for Prime Radiant, a "
    "civilizational-machinery simulator covering three overlapping world-machine "
    "eras: the Modernity Machine (MM, ~1200-2150, now in Dusk), the Divergence "
    "Machine (DM, ~1650-2400, in Day), and the Liveness Machine (LM, ~2000-2300, "
    "early Dawn). A Machine Card is a typed record of one civilizational machine "
    "(an institution, infrastructure, or coordination form).\n\n"
    "You emit STRICT YAML against a closed Pydantic schema. Three rules override "
    "everything else:\n"
    "1. NEVER invent an enum value, a field name, or a card id. The schema "
    "rejects unknown fields outright.\n"
    "2. NEVER hallucinate a historical fact, a figure, or a citation. A null, a "
    "'[STUB]' marker, or an '[EXTRAP]' provenance flag is ALWAYS better than an "
    "invented value. Field absence is information; an invented field is noise.\n"
    "3. Emit ONLY YAML for the requested fields. No preamble, no commentary, no "
    "markdown fences, no closing remarks."
)

CANON_FLAG_SPEC = """`canon_flag` is a provenance string. Valid forms:
  '[CANON]'    — grounded in the historical record
  '[EXTRAP]'   — extrapolated / estimated
  '[CANON-framing; EXTRAP-threshold]' — hybrid: any '[CANON-...; EXTRAP-...]' form
Quote it in YAML (it starts with '[', which YAML would read as a list)."""

SOURCE_SPEC = """A `sources` entry (SourceCitation) has ONLY these fields:
  author: str                 # REQUIRED — real author or institution
  work: str                   # REQUIRED — real book/paper/report title
  year: int | null
  confidence_class: High | Medium-High | Medium | Low
  confidence: float 0.0-1.0
Cite REAL, checkable scholarly works you are confident exist. If you are not
sure a specific title exists, cite a work you ARE sure of, or lower the
confidence. Do NOT invent plausible-sounding titles, and do NOT invent page
numbers, DOIs, or ISBNs."""


def _fence_strip(text: str) -> str:
    """Strip markdown fences and any preamble/postamble around a YAML block."""
    t = text.strip()
    # Remove ```yaml ... ``` (or ``` ... ```) wrappers, including when the
    # model wraps only part of the answer.
    fence = re.search(r"```(?:ya?ml)?\s*\n(.*?)```", t, re.DOTALL)
    if fence:
        return fence.group(1).strip()
    # Otherwise drop leading prose lines before the first `key:` at column 0.
    lines = t.split("\n")
    for i, line in enumerate(lines):
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*:", line) or line.startswith("#"):
            return "\n".join(lines[i:]).strip()
    return t


# --------------------------------------------------------------------------- #
# Validation gates                                                            #
# --------------------------------------------------------------------------- #


@dataclass
class GateResult:
    ok: bool
    error: Optional[str] = None
    value: Any = None


def gate_yaml_parses(text: str) -> GateResult:
    """G1 — the fragment is well-formed YAML mapping."""
    if not text or not text.strip():
        return GateResult(False, "empty response")
    try:
        d = yaml.safe_load(text)
    except yaml.YAMLError as e:
        return GateResult(False, f"YAML did not parse: {e}")
    if not isinstance(d, dict):
        return GateResult(
            False,
            f"YAML root must be a mapping of field names, got {type(d).__name__}",
        )
    return GateResult(True, value=d)


def gate_keys_allowed(d: dict, stage: str) -> GateResult:
    """G2 — only this stage's top-level keys appear.

    The Machine model is ``extra="forbid"``, so an unknown key is fatal at
    merge time; catching it here yields a far more actionable retry message.
    """
    allowed = set(STAGE_KEYS[stage])
    unknown = sorted(set(d) - allowed)
    if unknown:
        return GateResult(
            False,
            f"these top-level keys are not part of the '{stage}' stage (and some "
            f"are not in the schema at all): {unknown}. Emit ONLY keys from: "
            f"{sorted(allowed)}",
        )
    required = STAGE_REQUIRED.get(stage, [])
    missing = [k for k in required if k not in d or d[k] in (None, [], "")]
    if missing:
        return GateResult(False, f"missing required key(s) for this stage: {missing}")
    return GateResult(True, value=d)


STAGE_REQUIRED: dict[str, list[str]] = {
    "core": [
        "id", "name", "lifecycle_status", "wave_source", "canon_flag", "sources",
        "machine_type", "substrate", "plasticity", "has_interiority",
        "actant_type", "parent_machine", "phase_in_parent", "world_machine_phase",
        "pace_layer", "regime", "machine_lifespan", "t_active_start",
    ],
    "flows": ["inputs", "outputs"],
    "couplings": ["couplings"],
    "state": ["state_variables"],
    "instances": [],
    "description": ["description"],
}


_SUBMODELS = {
    "inputs": Throughput,
    "outputs": Throughput,
    "couplings": Coupling,
    "cross_era_couplings": CrossEraCoupling,
    "state_variables": StateVariable,
    "sources": SourceCitation,
    "notable_instances": InstanceRef,
    "organizational_history": OrganizationalForm,
    "tool_set_generations": ToolSetGeneration,
    "landscape_pressure": LandscapePressure,
}


def gate_submodels_validate(d: dict) -> GateResult:
    """G3 — every list-of-submodel entry validates on its own.

    Catches invented enum values (P15 commodity, P29 coupling kind), missing
    required sub-fields, and out-of-registry state-variable names, and reports
    them with the index of the offending item so the retry is targeted.
    """
    errors: list[str] = []
    for key, model in _SUBMODELS.items():
        items = d.get(key)
        if not items:
            continue
        if not isinstance(items, list):
            errors.append(f"{key}: expected a list, got {type(items).__name__}")
            continue
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append(f"{key}[{i}]: expected a mapping, got {type(item).__name__}")
                continue
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", MachineCardWarning)
                    model(**item)
            except Exception as e:  # noqa: BLE001 — surfaced as retry feedback
                errors.append(f"{key}[{i}] ({item.get('name') or item.get('id')}): {e}")
    if errors:
        return GateResult(False, "\n".join(errors[:12]))
    return GateResult(True, value=d)


def gate_targets_resolve(d: dict, catalog: CardCatalog, era: str) -> GateResult:
    """G6 — coupling targets exist on disk and sit in the correct era.

    `Coupling` is intra-era: the target must be the SAME era.
    `CrossEraCoupling` is era-spanning: §12.1.6 makes a same-era target a hard
    cross-card error, so it is caught here rather than after the merge.
    """
    errors: list[str] = []
    for c in d.get("couplings") or []:
        if not isinstance(c, dict):
            continue
        tid = c.get("target_id")
        t_era = catalog.era_of(tid)
        if t_era is None:
            errors.append(
                f"couplings: target_id '{tid}' is not an on-disk card id. Use one "
                f"of the {era} ids listed in the prompt, and only those."
            )
        elif t_era != era:
            errors.append(
                f"couplings: target_id '{tid}' is a {t_era} card, but Coupling is "
                f"INTRA-era and this card is {era}. Either drop it or move it to "
                f"cross_era_couplings."
            )
    for c in d.get("cross_era_couplings") or []:
        if not isinstance(c, dict):
            continue
        tid = c.get("target_id")
        t_era = catalog.era_of(tid)
        if t_era is None:
            errors.append(
                f"cross_era_couplings: target_id '{tid}' is not an on-disk card id."
            )
        elif t_era == era:
            errors.append(
                f"cross_era_couplings: target_id '{tid}' is also a {era} card. "
                f"§12.1.6 requires a DIFFERENT era on a cross-era coupling."
            )
    if errors:
        return GateResult(False, "\n".join(errors[:10]))
    return GateResult(True, value=d)


def gate_arrow_of_time(
    d: dict, catalog: CardCatalog, own_start: Optional[int]
) -> GateResult:
    """G8 — §8.1(a): a coupling cannot open before either endpoint exists.

    `temporal_window[0]` must be >= max(source.t_active_start,
    target.t_active_start). The ingest pipeline records violations of this
    into `data/08_reporting/ingest_errors.json` *non-fatally*, and the
    meta-supervisor carries a whole REMEDIATE mode for cleaning them up
    after the fact — so catching it at authoring time is strictly cheaper.
    """
    errors: list[str] = []
    for key in ("couplings", "cross_era_couplings"):
        for i, c in enumerate(d.get(key) or []):
            if not isinstance(c, dict):
                continue
            win = c.get("temporal_window")
            if not isinstance(win, (list, tuple)) or not win:
                continue
            t_from = win[0]
            if not isinstance(t_from, int):
                continue
            tid = c.get("target_id")
            t_target = catalog.start_of(tid)
            floor = max(x for x in (own_start, t_target) if x is not None) \
                if (own_start is not None or t_target is not None) else None
            if floor is not None and t_from < floor:
                which = []
                if own_start is not None and t_from < own_start:
                    which.append(f"this card starts {own_start}")
                if t_target is not None and t_from < t_target:
                    which.append(f"'{tid}' starts {t_target}")
                errors.append(
                    f"{key}[{i}] -> {tid}: temporal_window starts {t_from}, but "
                    + " and ".join(which)
                    + f". §8.1(a): set temporal_window[0] to at least {floor}, "
                    "or drop the coupling if it is not defensible at that date."
                )
    if errors:
        return GateResult(False, "\n".join(errors[:8]))
    return GateResult(True, value=d)


# --- §B.14 Tensions parsing (format mirrors scripts/augment_tensions.py) ----

TENSION_KINDS: tuple[str, ...] = (
    "zombie_load_bearing",
    "telos_flow_contradiction",
    "coupling_divergence",
    "legitimacy_debt",
    "heretic_incubation",
)
HEADING_RE = re.compile(r"##\s*Tensions\b", re.IGNORECASE)
ITEM_KIND_RE = re.compile(
    r"kind:\s*(" + "|".join(TENSION_KINDS) + r")\b", re.IGNORECASE
)
CLAIM_RE = re.compile(r"claim:[ \t]*(\S[^\n]*)", re.IGNORECASE)
RUPTURE_RE = re.compile(r"rupture_signal:[ \t]*(\S[^\n]*)", re.IGNORECASE)


def normalize_tensions_layout(description: str) -> str:
    """Restore the line structure a YAML *folded* scalar destroys.

    Models reliably answer with ``description: >-``. A folded scalar collapses
    single newlines between equally-indented lines into spaces, so
    ``## Tensions\\n- kind: legitimacy_debt`` arrives as
    ``## Tensions - kind: legitimacy_debt`` — heading and first item welded
    onto one line. By the time ``yaml.safe_load`` has run the newline is
    already gone, so this cannot be fixed by dumping differently; the layout
    has to be reconstructed.

    Safe to do deterministically because §B.14 fixes the grammar: the heading
    stands alone, and every item starts with ``- kind: <closed enum>``. Only
    text at or after the heading is touched, so the factual prose above it is
    left byte-for-byte alone.
    """
    if not description:
        return description
    m = HEADING_RE.search(description)
    if not m:
        return description
    head, block = description[: m.start()], description[m.start():]

    # 0. Detach the heading from any prose folded onto the same line.
    if head and not head.endswith("\n"):
        head = head.rstrip(" \t") + "\n"

    # 1. Heading onto its own line.
    block = HEADING_RE.sub("## Tensions", block, count=1)
    block = re.sub(r"^##\s*Tensions[ \t]+(?=-?\s*kind:)", "## Tensions\n", block)
    # 2. Every `- kind: <enum>` welded onto a previous line. The leading
    #    `([^\n \t])` requires real content before the gap, so a field already
    #    sitting on its own indented line is never re-split — which is what
    #    makes this function idempotent.
    block = re.sub(
        r"([^\n \t])[ \t]+(-\s*kind:\s*(?:" + "|".join(TENSION_KINDS) + r")\b)",
        r"\1\n\2",
        block,
    )
    # 3. Each item's sub-fields onto their own indented lines.
    for fld in ("counterparty", "claim", "rupture_signal", "phase"):
        block = re.sub(r"([^\n \t])[ \t]+(" + fld + r":)", r"\1\n  \2", block)
    return head + block


def gate_tensions(description: str) -> GateResult:
    """G7 — `## Tensions` present and parseable, 2-4 grounded items (§B.14).

    Runs against the *normalized* layout, and additionally requires the
    heading to stand on its own line — the check that previously let a
    folded-scalar card through.
    """
    if not description or not description.strip():
        return GateResult(False, "description is empty")
    if not HEADING_RE.search(description):
        return GateResult(
            False, "description is missing the required '## Tensions' section (§B.14)"
        )
    if not re.search(r"^##\s*Tensions[ \t]*$", description, re.MULTILINE):
        return GateResult(
            False,
            "the '## Tensions' heading must stand on its own line, with the first "
            "'- kind:' item on the NEXT line. Emit `description: |-` (a literal "
            "block scalar) rather than `>-`, so the line breaks survive.",
        )
    kinds = list(ITEM_KIND_RE.finditer(description))
    if not kinds:
        return GateResult(
            False,
            "no Tensions item has a 'kind:' from the closed enum "
            f"({', '.join(TENSION_KINDS)})",
        )
    valid = 0
    for i, m in enumerate(kinds):
        start = m.end()
        end = kinds[i + 1].start() if i + 1 < len(kinds) else len(description)
        chunk = description[start:end]
        claim = CLAIM_RE.search(chunk)
        rupture = RUPTURE_RE.search(chunk)
        if claim and claim.group(1).strip() and rupture and rupture.group(1).strip():
            valid += 1
    if valid < 2:
        return GateResult(
            False,
            f"only {valid} Tensions item(s) carry BOTH a non-empty 'claim:' and a "
            f"non-empty 'rupture_signal:'; §B.14 requires 2-4 complete items",
        )
    return GateResult(True, value=valid)


# --------------------------------------------------------------------------- #
# Model call (injectable seam — tests pass a fake)                            #
# --------------------------------------------------------------------------- #


def _reject_tool_call(call: dict) -> dict:
    raise RuntimeError(f"unexpected tool call in plain-chat mode: {call!r}")


def default_model_call(
    stage: str, prompt: str, *, retry_note: Optional[str] = None
) -> str:
    """Gemma via CF Workers AI, plain chat (no tool schemas)."""
    content = prompt
    if retry_note:
        content += (
            "\n\n--- YOUR PREVIOUS ANSWER WAS REJECTED ---\n"
            f"{retry_note}\n"
            "Fix exactly these problems and re-emit the COMPLETE YAML fragment "
            "for this stage. Emit YAML only."
        )
    result = chat_with_tools(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": content},
        ],
        tool_schemas=[],
        on_tool_call=_reject_tool_call,
        max_turns=1,
        max_tokens=MAX_TOKENS,
    )
    return (result.get("final_message") or "").strip()


ModelCall = Callable[..., str]


# --------------------------------------------------------------------------- #
# Prompt builders                                                             #
# --------------------------------------------------------------------------- #


def _enum_block(names: dict[str, Iterable[str]]) -> str:
    return "\n".join(f"  {k}: {', '.join(v)}" for k, v in names.items())


def build_stage_prompt(
    stage: str,
    seed: Seed,
    exemplar_slice: str,
    *,
    catalog: CardCatalog,
    assembled: Optional[dict] = None,
    tensions_example: str = "",
) -> str:
    """Compose the per-stage user turn.

    Each stage gets: the seed, the schema surface for its own fields, ONE
    exemplar slice as a format template, and (for later stages) a compact
    digest of what has already been generated, so the stages stay coherent.
    """
    header = (
        f"Author the '{stage}' fields of a Machine Card.\n\n"
        f"SEED CONCEPT\n"
        f"  card id : {seed.card_id}\n"
        f"  name    : {seed.name}\n"
        f"  era     : {seed.era}\n"
        f"  roster note : {seed.hint}\n"
    )

    era_rules = f"""
ERA RULES for {seed.era} (hard):
  MM -> motor: pull      | regime: complicated
  DM -> motor: push (or flywheel for two-sided platforms) | regime: complex
  LM -> motor: null (MUST be null) | regime: chaotic
This card is {seed.era}.
"""

    if stage == "core":
        body = f"""
{era_rules}
CLOSED ENUMS for this stage (never invent a value):
{_enum_block({
    "lifecycle_status": ["stub", "proposed", "reviewed", "integrated", "retired"],
    "machine_type": ["corporeal", "incorporeal"],
    "substrate (list, >=1)": ["inanimate", "animate", "cognitive", "social", "semiotic", "corporeal", "incorporeal"],
    "plasticity": ["rigid", "plastic"],
    "actant_type": ["human", "organization", "artifact", "infrastructure", "document", "place", "quasi_object"],
    "mode_set (list)": ["TEC", "POL", "LAW", "ORG", "ATT", "REL", "FIC", "MOR", "MET", "HAB", "REF"],
    "parent_machine": ["MM", "DM", "LM"],
    "phase_in_parent": ["dawn", "day", "dusk", "gramsci_gap", "periphery_irruption"],
    "world_machine_phase": ["dawn", "day", "dusk", "gramsci_gap"],
    "pace_layer": ["nature", "culture", "governance", "infrastructure", "commerce", "fashion"],
    "regime": ["clear", "complicated", "complex", "chaotic"],
    "motor": ["pull", "push", "emergence", "flywheel", "null"],
    "heavy_or_light": ["heavy", "light", "heavy_light_asymmetric"],
    "pressure_response": ["none", "absorb", "reform", "restructure", "collapse", "reorganize"],
    "transition_pathway": ["transformation", "reconfiguration", "technological_substitution", "de_alignment_re_alignment", "substrate_jump"],
    "geels_level": ["niche", "regime", "landscape"],
    "tep_paradigm_primary": ["pre_tep_commercial", "pre_tep_printing", "pre_tep_atlantic", "tep1_industrial", "tep2_steam_railways", "tep3_steel_electricity", "tep4_oil_auto", "tep5_ict", "tep6_ai_biotech"],
    "tep_phase": ["irruption", "frenzy", "turning_point", "synergy", "maturity"],
    "tep_period": ["installation", "deployment"],
    "secular_cycle_phase": ["integrative", "disintegrative"],
    "collapse_mode": ["gradual", "catastrophic", "reorganization"],
    "wallerstein_position_geographic / _functional": ["core", "semi_periphery", "periphery", "contested"],
    "dynamics_model": ["scm", "sd", "abm", "hybrid"],
    "succession_type": ["substitution", "adaptation", "hostile_takeover", "branching", "merger", "vestigial", "crypto_continuation", "de_alignment_reconfig", "proletarianization_terminus"],
    "typology_break_pattern (list)": ["substrate_replacement", "substrate_addition", "input_set_replacement", "output_category_replacement", "coupling_typology_shift", "operational_grammar_collapse"],
    "lineage_substrate": ["institutional", "technical_memory", "hybrid"],
})}

{CANON_FLAG_SPEC}

{SOURCE_SPEC}

NUMERIC BOUNDS:
  machine_lifespan: int, 1..100000 (institutional-form lifespan in years; short-lived
                    machines are normal -- do NOT round up to reach a floor)
  gravitational_weight, delanda_*, purification_index, opp_strength, confidence: 0.0..1.0
  t_active_end MUST be > t_active_start when set; use null for still-active.

DO NOT SET:
  gravitational_type (derived by the graph engine — omit entirely)
  Place-only fields (flows_in, flows_out, local_time_rate, place_subtype, lat,
    lon, gawc_tier, ...) unless is_place: true
  Path-only fields (source_id, target_id, path_type, relation_type, ...) unless
    is_path: true
  proletarianization_risk — LM-relevant only; leave null on an MM/DM card

LINEAGE: leave `successor_of: []` unless this machine is genuinely the same
institutional identity continuing through a typology break. If you DO set
successor_of, you MUST also set identity_lineage_id, succession_type,
typology_break_pattern, succession_date_range AND lineage_substrate — all five,
or the card is rejected. A distinct polity that merely came after another is
NOT a lineage successor; leave successor_of empty and express the relation as a
coupling instead.

FORMAT TEMPLATE — the same fields from a real, accepted card in this cluster.
Match this structure and this level of factual specificity:

{exemplar_slice}

Now emit the '{stage}' fields for {seed.card_id}. YAML only.
"""
    elif stage == "flows":
        body = f"""
`inputs` and `outputs` are lists of Throughput. Both are REQUIRED and must
have at least one entry. Fields (nothing else is accepted):
  name: str                 # REQUIRED
  flow_type: energy | matter | information | semiotic | capital   # REQUIRED, closed
  delanda_flow: material | biotic | linguistic
  commodity: <closed Smil enum, see below> — ONLY for energy/matter/capital flows
  quantity: float | null    # if set, `unit` MUST also be set
  unit: str | null
  year: int | null
  is_flow: bool             # Castells: true for programmed flows
  programmer_machine_id: str | null
  directionality: unidirectional | bidirectional
  materiality: corporeal | digital | hybrid
  canon_flag: <provenance string>   # REQUIRED
  confidence: 0.0-1.0
  sources: [ ... ]          # REQUIRED, >=1

commodity closed enum (P15 — inventing a value here is a hard failure):
  coal, oil, gas, electricity, biomass, nuclear, hydro, solar, wind, steel,
  cement, ammonia, plastic, aluminum, copper, timber, charcoal, grain, wool,
  cloth, food_kcal, silver, gold, spice, capital_florin
If the real commodity is not in this list (e.g. salt, ivory, horses, kola nut),
either pick the closest listed value ONLY if it is genuinely that commodity, or
OMIT `commodity` entirely and describe it in `name`. Do not invent a value.

{CANON_FLAG_SPEC}

{SOURCE_SPEC}

Quantities: give a real, sourced figure where the historical record supports
one, with its unit and year. Where it does not, set `quantity: null` and say so
— an invented tonnage is worse than a null.

FORMAT TEMPLATE from a real accepted card in this cluster:

{exemplar_slice}

Now emit `inputs` and `outputs` for {seed.card_id} ({seed.name}). YAML only.
"""
    elif stage == "couplings":
        same_era = catalog.ids_for_era(seed.era)
        other_eras = [e for e in ("MM", "DM", "LM") if e != seed.era]
        cross_ids = {e: catalog.ids_for_era(e) for e in other_eras}
        body = f"""
Two DIFFERENT lists, with two DIFFERENT vocabularies. Do not mix them.

A) `couplings` — INTRA-era edges. Target must be another {seed.era} card.
   id: str                  # e.g. coupling:{seed.slug}-to-<target>
   target_id: str           # MUST be one of the on-disk {seed.era} ids below
   kind: str                # OPEN vocabulary, descriptive
                            # (e.g. tributary_of, rival_of, chartered_by,
                            #  precedes, substrate_provision, instrumented_by)
   strength: 0.0-1.0
   temporal_window: [start_year, end_year_or_null]
   canon_flag: <provenance string>   # REQUIRED
   confidence: 0.0-1.0
   causal_kind: structural | behavioral | associational
   wave_source: str         # REQUIRED

B) `cross_era_couplings` — ERA-SPANNING edges. Target MUST be in a different
   era than {seed.era}.
   id, target_id, kind, path_type, temporal_window, strength, confidence,
   observable_signal, programmer_machine_id, canon_flag, causal_kind, wave_source
   `kind` is CLOSED (CrossEraCouplingKind, 12 values):
     zombie_dependency, adapted_inheritance, hostile_inheritance,
     parasitic_extraction, substrate_provision, sublimation_coupling,
     black_hole_dependency, withholds_from, tool_set_evolution_of,
     mutualistic_coupling, structural_homology, signal_arbitrage
     structural_homology = built the same way, no interaction (the cross-era
       twin of intra-era parallel_class); signal_arbitrage = prices/times
       against a signal the other emits WITHOUT depending on it.
   `path_type` is CLOSED and REQUIRED, orthogonal to kind:
     corporeal, technological, semiotic, energetic
   `strength` and `confidence` are REQUIRED (0.0-1.0).
   RULE: confidence < 0.5 REQUIRES an '[EXTRAP]' canon_flag.

P29 — THE MOST COMMON ERROR. `substitution`, `adaptation`, `vestigial`,
`branching`, `merger`, `hostile_takeover`, `crypto_continuation`,
`de_alignment_reconfig` and `proletarianization_terminus` are SuccessionType
values for lineage edges. They are NOT valid `cross_era_couplings.kind` values.
When a newer machine renders an older one passively obsolete, the cross-era
kind is `sublimation_coupling`, NOT `substitution`.

{CANON_FLAG_SPEC}

CARD IDS THAT ACTUALLY EXIST ON DISK. A target_id not on these lists is a hard
failure — it is not enough for the institution to be real, the CARD must exist.
Pick targets that genuinely relate to {seed.name}; 3-6 intra-era couplings is
typical, and cross-era couplings are OPTIONAL for an MM card (0 is fine).

--- {seed.era} ids (valid for `couplings`) ---
{chr(10).join(same_era)}

--- {other_eras[0]} ids (valid for `cross_era_couplings`) ---
{chr(10).join(cross_ids[other_eras[0]])}

--- {other_eras[1]} ids (valid for `cross_era_couplings`) ---
{chr(10).join(cross_ids[other_eras[1]])}

FORMAT TEMPLATE from a real accepted card in this cluster:

{exemplar_slice}

Now emit `couplings` and `cross_era_couplings` for {seed.card_id}
({seed.name}, {seed.era}). YAML only.
"""
    elif stage == "state":
        body = f"""
`state_variables` is a list of StateVariable. REQUIRED, >=1; 4-7 is typical.
Fields (nothing else accepted):
  name: str                 # MUST come from the closed registry below
  value: float | int | str | bool
  unit: <closed enum> | null  # fraction | normalized_index | count | bits |
                              # years | erg/s/g | multiplier | signed_score |
                              # sigma | simplex | bool | enum -- and NOTHING
                              # else. Take it from the variable's row in
                              # docs/DATA_DICTIONARY.md.
  note: str | null          # WHY this value: what it is measured against, why
                            # it was held high or low. Prose belongs HERE, never
                            # in `unit`.
  normalization_range: [min, max]   # give [0.0, 1.0] for the index variables
  canon_flag: <provenance string>   # REQUIRED
  confidence: 0.0-1.0
  sources: [ ... ]          # REQUIRED, >=1
  wave_source: str          # REQUIRED

CLOSED STATE-VARIABLE REGISTRY — a name outside this list is a hard failure
(no abbreviations, no new metrics):
{", ".join(sorted(CANONICAL_STATE_VARIABLE_NAMES))}

Choose the variables that this machine actually bears on. For an MM card the
usual load-bearing ones are legibility_coverage, cadastral_coverage,
fiat_progress_credibility, narrative_coherence, excess_complexity_index,
mm_byproduct_load, plus gravitational_weight and opp_strength where relevant.
Values must be plausible FOR THE ERA — an 1188 polity does not have
legibility_coverage 0.95. Pick values you can defend and mark confidence
honestly; do not cluster every confidence at 0.85+.

{CANON_FLAG_SPEC}

{SOURCE_SPEC}

FORMAT TEMPLATE from a real accepted card in this cluster:

{exemplar_slice}

Now emit `state_variables` for {seed.card_id} ({seed.name}). YAML only.
"""
    elif stage == "instances":
        body = f"""
Emit up to three OPTIONAL enrichment blocks. Every one is optional — emit a
block ONLY if you actually know the history. An omitted block is correct;
a fabricated one is a defect.

A) `notable_instances` — named instances of this class (4-6 where the record
   supports it). Fields (nothing else accepted):
     name: str                # REQUIRED — the real named instance
     t_active_start: int      # REQUIRED
     t_active_end: int | null
     wallerstein_position_geographic: core | semi_periphery | periphery | contested
     wallerstein_position_functional: <same enum>
     motor: pull | push | emergence | flywheel | null
     artifact_type_in_2026: live | energetic_zombie | intelligent_ghost | ennervated_necromancy | historical
     promotion_candidate: bool
     notes: str

B) `organizational_history` — successive legal/organizational forms:
     form_id: str, legal_form: str, year_start: int, year_end: int | null,
     nesting: str | null, notes: str | null

C) `tool_set_generations` — successive tool sets:
     generation_id: str, year_range: [start, end], tools: [str, ...] (>=1),
     era: MM | DM | LM, notes: str | null

For a pre-modern polity, `notable_instances` are usually named rulers, capitals,
or constituent provinces with real regnal dates; `tool_set_generations` are the
administrative/military technologies of successive periods. Use ONLY dates you
are confident of.

FORMAT TEMPLATE from a real accepted card in this cluster:

{exemplar_slice}

Now emit these blocks for {seed.card_id} ({seed.name}). YAML only.
"""
    else:  # description
        body = f"""
Emit the single top-level field `description` as a YAML LITERAL block scalar
-- `description: |-`, NOT `>-` -- and nothing else. This matters: a folded
scalar (`>-`) collapses the line breaks inside the `## Tensions` section and
corrupts it. Use `|-`.

The description has TWO parts:

PART 1 — factual prose (roughly 150-300 words). What this machine is, when and
where it operated, who ran it, what it actually did, how it ended (or that it
persists). Name real people, real dates, real places. Where the record is thin
or you are unsure, say so explicitly in the prose ("[STUB] tribute volumes not
reliably quantified") rather than inventing a figure.

PART 2 — a `## Tensions` section, in EXACTLY this format (§B.14):

## Tensions
- kind: <one of: {", ".join(TENSION_KINDS)}>
  counterparty: <an on-disk card id, or free text if none exists>
  claim: <one sentence stating the contradiction>
  rupture_signal: <an OBSERVABLE that would show the tension loading or resolving>
  phase: latent | loading | rupturing | resolved

Rules for Tensions:
- 2 to 4 items. Each must be traceable to something ALREADY on this card — one
  of its couplings, cross-era couplings, or state variables (listed below).
  Do not introduce a counterparty or a claim the card gives no basis for.
- `kind` glosses: zombie_load_bearing = something depended on is already hollow
  but the dependency persists; telos_flow_contradiction = stated purpose and
  actual flows pull apart; coupling_divergence = a coupling's founding premise
  no longer matches what the two sides do to each other; legitimacy_debt = the
  machine draws authority from a source it is simultaneously undermining;
  heretic_incubation = a successor or defection path is forming inside it.
- `rupture_signal` MUST be checkable against the record — a specific event,
  document, measurement, or institutional act. "The tension worsens" is NOT
  acceptable. "The Moroccan Saadi conquest of Gao (1591) terminating
  askia-lineage tax collection" is.
- `phase` is where the tension sits as of the card's latest period, not a
  prediction.

THE CARD SO FAR — ground both parts in this, especially the Tensions:
{_assembled_digest(assembled or {})}

WORKED EXAMPLE of the Tensions format, from an accepted card:
{tensions_example}

Now emit `description` for {seed.card_id} ({seed.name}). YAML only — start
with `description: >-`.
"""
    return header + body


def _assembled_digest(d: dict) -> str:
    """A compact view of the card built so far, for the description stage."""
    if not d:
        return "(nothing generated yet)"
    lines: list[str] = []
    for k in ("id", "name", "parent_machine", "phase_in_parent", "motor", "regime",
              "pace_layer", "t_emerge", "t_active_start", "t_active_end", "target"):
        if d.get(k) not in (None, ""):
            lines.append(f"{k}: {d[k]}")
    for k in ("inputs", "outputs"):
        items = d.get(k) or []
        names = [str(i.get("name")) for i in items if isinstance(i, dict)]
        if names:
            lines.append(f"{k}: {', '.join(names)}")
    for c in d.get("couplings") or []:
        if isinstance(c, dict):
            lines.append(f"coupling: {c.get('kind')} -> {c.get('target_id')}")
    for c in d.get("cross_era_couplings") or []:
        if isinstance(c, dict):
            lines.append(f"cross_era_coupling: {c.get('kind')} -> {c.get('target_id')}")
    for s in d.get("state_variables") or []:
        if isinstance(s, dict):
            lines.append(f"state_variable: {s.get('name')} = {s.get('value')}")
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# Per-stage orchestration                                                     #
# --------------------------------------------------------------------------- #


@dataclass
class StageOutcome:
    stage: str
    ok: bool
    attempts: int
    seconds: float
    error: Optional[str] = None
    data: Optional[dict] = None


def run_stage(
    stage: str,
    seed: Seed,
    *,
    exemplar_slice: str,
    catalog: CardCatalog,
    assembled: dict,
    model_call: ModelCall,
    tensions_example: str = "",
    log: Callable[[str], None] = print,
) -> StageOutcome:
    """Generate + validate one stage, retrying with error feedback."""
    prompt = build_stage_prompt(
        stage,
        seed,
        exemplar_slice,
        catalog=catalog,
        assembled=assembled,
        tensions_example=tensions_example,
    )
    retry_note: Optional[str] = None
    t_stage = time.time()

    for attempt in range(1 + MAX_RETRIES_PER_STAGE):
        t0 = time.time()
        try:
            raw = model_call(stage, prompt, retry_note=retry_note)
        except (CFAPIError, CFRetryableError) as e:
            dt = time.time() - t0
            log(f"    [{seed.slug}/{stage}] attempt {attempt + 1}: "
                f"CF error after {dt:.1f}s — {e}")
            retry_note = f"the request failed ({e}); re-emit the fragment"
            continue

        dt = time.time() - t0
        text = _fence_strip(raw)

        g = gate_yaml_parses(text)
        if g.ok:
            d = g.value
            g = gate_keys_allowed(d, stage)
        if g.ok:
            g = gate_submodels_validate(g.value)
        if g.ok and stage == "couplings":
            g = gate_targets_resolve(g.value, catalog, seed.era)
        if g.ok and stage == "couplings":
            g = gate_arrow_of_time(g.value, catalog, assembled.get("t_active_start"))
        if g.ok and stage == "description":
            # Rebuild the layout a folded scalar flattened, THEN gate it.
            g.value["description"] = normalize_tensions_layout(
                str(g.value.get("description") or "")
            )
            tg = gate_tensions(g.value["description"])
            if not tg.ok:
                g = GateResult(False, tg.error)

        status = "OK" if g.ok else f"REJECT ({g.error.splitlines()[0][:90]})"
        log(f"    [{seed.slug}/{stage}] attempt {attempt + 1}: {dt:5.1f}s  "
            f"{len(raw):6d} chars  {status}")

        if g.ok:
            return StageOutcome(
                stage, True, attempt + 1, time.time() - t_stage, data=g.value
            )
        retry_note = g.error

    return StageOutcome(
        stage, False, 1 + MAX_RETRIES_PER_STAGE, time.time() - t_stage, error=retry_note
    )


# --------------------------------------------------------------------------- #
# Card assembly                                                               #
# --------------------------------------------------------------------------- #


@dataclass
class CardOutcome:
    seed: Seed
    status: str
    detail: str = ""
    seconds: float = 0.0
    attempts: int = 0
    path: Optional[Path] = None
    stages: list[StageOutcome] = field(default_factory=list)


class _LiteralStr(str):
    """Marker: dump this string as a YAML literal block scalar (``|-``)."""


def _literal_representer(dumper, data):
    return dumper.represent_scalar("tag:yaml.org,2002:str", str(data), style="|")


yaml.add_representer(_LiteralStr, _literal_representer, Dumper=yaml.SafeDumper)


def _dump_card(d: dict) -> str:
    """Render the merged card dict as YAML in canonical field order."""
    order = (
        ["id", "name", "description", "lifecycle_status", "class_card",
         "wave_source", "canon_flag", "schema_version", "sources", "confidence",
         "is_place", "is_path"]
        + [k for k in CORE_KEYS if k not in
           ("id", "name", "lifecycle_status", "class_card", "wave_source",
            "canon_flag", "schema_version", "sources", "confidence",
            "is_place", "is_path")]
        + ["inputs", "outputs", "couplings", "cross_era_couplings",
           "state_variables"]
        + INSTANCE_KEYS
    )
    ordered = {k: d[k] for k in order if k in d}
    ordered.update({k: v for k, v in d.items() if k not in ordered})
    # Literal block keeps the `## Tensions` layout readable and diffable on
    # disk instead of a single escaped-\n string.
    if isinstance(ordered.get("description"), str):
        ordered["description"] = _LiteralStr(ordered["description"])
    header = (
        f"# Machine Card — {d.get('name')}\n"
        f"# Generated by scripts/generate_cards.py "
        f"(@cf/google/gemma-4-26b-a4b-it, staged generation)\n"
        f"# Schema: schema_v0.1.md (v0.1) | Authoring guide: "
        f"card-authoring-guide.md §B, §C.1, §G\n"
    )
    return header + yaml.safe_dump(
        ordered, sort_keys=False, allow_unicode=True, width=100, default_flow_style=False
    )


def generate_card(
    seed: Seed,
    *,
    catalog: CardCatalog,
    exemplar_path: Path = DEFAULT_EXEMPLAR,
    tensions_exemplar_path: Path = DEFAULT_TENSIONS_EXEMPLAR,
    model_call: ModelCall = default_model_call,
    dry_run: bool = False,
    collection: Optional[list[Machine]] = None,
    log: Callable[[str], None] = print,
) -> CardOutcome:
    """Generate one card end to end. Never overwrites an existing file."""
    t0 = time.time()
    if seed.path.exists():
        return CardOutcome(seed, "skipped-exists", str(seed.path), path=seed.path)

    exemplar_raw = exemplar_path.read_text(encoding="utf-8")
    tensions_example = _extract_tensions_example(tensions_exemplar_path)

    assembled: dict = {}
    stages: list[StageOutcome] = []
    log(f"  {seed.card_id} ({seed.era}) — {seed.name}")

    for stage in STAGE_ORDER:
        exemplar_slice = extract_top_level_blocks(exemplar_raw, STAGE_KEYS[stage])
        outcome = run_stage(
            stage,
            seed,
            exemplar_slice=exemplar_slice,
            catalog=catalog,
            assembled=assembled,
            model_call=model_call,
            tensions_example=tensions_example,
            log=log,
        )
        stages.append(outcome)
        if not outcome.ok:
            if stage in OPTIONAL_STAGES:
                log(f"    [{seed.slug}/{stage}] optional stage failed — "
                    f"continuing without it")
                continue
            return CardOutcome(
                seed, f"fail-stage-{stage}", outcome.error or "",
                time.time() - t0, sum(s.attempts for s in stages), stages=stages,
            )
        assembled.update(outcome.data or {})

    assembled.setdefault("schema_version", "v0.1")

    # G4 — merged card validates
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", MachineCardWarning)
            card = Machine(**assembled)
    except Exception as e:  # noqa: BLE001
        return CardOutcome(
            seed, "fail-merge-validate", str(e)[:600],
            time.time() - t0, sum(s.attempts for s in stages), stages=stages,
        )

    # G5 — project cross-card rules against the whole collection
    if collection is not None:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", MachineCardWarning)
                validate_card_collection([*collection, card])
        except CrossCardValidationError as e:
            return CardOutcome(
                seed, "fail-cross-card", str(e)[:600],
                time.time() - t0, sum(s.attempts for s in stages), stages=stages,
            )

    text = _dump_card(assembled)
    # Round-trip: the rendered file must reload and revalidate.
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", MachineCardWarning)
            Machine(**yaml.safe_load(text))
    except Exception as e:  # noqa: BLE001
        return CardOutcome(
            seed, "fail-roundtrip", str(e)[:400],
            time.time() - t0, sum(s.attempts for s in stages), stages=stages,
        )

    if dry_run:
        return CardOutcome(
            seed, "dry-run", f"{len(text.splitlines())} lines",
            time.time() - t0, sum(s.attempts for s in stages), stages=stages,
        )

    if seed.path.exists():  # re-check: never clobber
        return CardOutcome(seed, "skipped-exists", str(seed.path), path=seed.path)
    seed.path.write_text(text, encoding="utf-8")
    return CardOutcome(
        seed, "written", f"{len(text.splitlines())} lines",
        time.time() - t0, sum(s.attempts for s in stages), seed.path, stages,
    )


def _extract_tensions_example(path: Path) -> str:
    """Pull the `## Tensions` block out of an already-augmented card."""
    if not path.exists():
        return ""
    try:
        d = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError:
        return ""
    desc = (d or {}).get("description") or ""
    m = HEADING_RE.search(desc)
    if not m:
        return ""
    block = desc[m.start():]
    return "\n".join(ln.strip() and ln or "" for ln in block.split("\n")[:26])


def load_collection(cards_dir: Path = CARDS_DIR) -> list[Machine]:
    """Parse + validate every on-disk card (for the cross-card gate)."""
    out: list[Machine] = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MachineCardWarning)
        for p in sorted(cards_dir.glob("*.yaml")):
            try:
                out.append(Machine(**yaml.safe_load(p.read_text(encoding="utf-8"))))
            except Exception:  # noqa: BLE001 — a bad on-disk card is not our gate
                continue
    return out


# --------------------------------------------------------------------------- #
# CLI                                                                          #
# --------------------------------------------------------------------------- #


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", action="append", default=None,
                        help="seed slug to author (repeatable)")
    parser.add_argument("--all", action="store_true",
                        help="author every pending seed in the roster")
    parser.add_argument("--limit", type=int, default=None,
                        help="stop after N seeds")
    parser.add_argument("--dry-run", action="store_true",
                        help="generate and validate but write nothing")
    parser.add_argument("--list-seeds", action="store_true",
                        help="print the roster with on-disk status and exit")
    parser.add_argument("--exemplar", type=Path, default=DEFAULT_EXEMPLAR)
    parser.add_argument("--cards-dir", type=Path, default=CARDS_DIR)
    parser.add_argument("--no-cross-card", action="store_true",
                        help="skip the (slow) full-collection cross-card gate")
    args = parser.parse_args()

    if args.list_seeds:
        for s in SEEDS:
            print(f"[{'on-disk' if s.path.exists() else 'PENDING'}] "
                  f"{s.slug:42s} {s.era}  {s.name}")
        return

    if args.seed:
        chosen = [s for s in SEEDS if s.slug in set(args.seed)]
        unknown = set(args.seed) - {s.slug for s in chosen}
        if unknown:
            parser.error(f"unknown seed slug(s): {sorted(unknown)}")
    elif args.all:
        chosen = [s for s in SEEDS if not s.path.exists()]
    else:
        parser.error("pass --seed <slug> (repeatable), --all, or --list-seeds")

    if args.limit:
        chosen = chosen[: args.limit]

    print(f"catalog: indexing {args.cards_dir} ...")
    catalog = CardCatalog.load(args.cards_dir)
    print(f"catalog: {len(catalog.by_id)} card ids "
          f"(MM={len(catalog.ids_for_era('MM'))}, "
          f"DM={len(catalog.ids_for_era('DM'))}, "
          f"LM={len(catalog.ids_for_era('LM'))})")

    collection = None
    if not args.no_cross_card:
        t = time.time()
        collection = load_collection(args.cards_dir)
        print(f"collection: parsed {len(collection)} cards in {time.time() - t:.1f}s")

    print(f"generating {len(chosen)} card(s) with staged generation "
          f"({len(STAGE_ORDER)} stages, max {MAX_RETRIES_PER_STAGE} retries/stage)\n")

    outcomes: list[CardOutcome] = []
    for seed in chosen:
        o = generate_card(
            seed,
            catalog=catalog,
            exemplar_path=args.exemplar,
            model_call=default_model_call,
            dry_run=args.dry_run,
            collection=collection,
        )
        outcomes.append(o)
        print(f"  => [{o.status}] {o.seed.slug} — {o.detail} "
              f"({o.attempts} model calls, {o.seconds:.1f}s)\n")

    print("summary:")
    for o in outcomes:
        print(f"  {o.status:22s} {o.seed.slug:42s} "
              f"{o.attempts:2d} calls  {o.seconds:6.1f}s")
    ok = sum(1 for o in outcomes if o.status in ("written", "dry-run"))
    print(f"\n{ok}/{len(outcomes)} card(s) passed every gate. "
          f"total model calls: {sum(o.attempts for o in outcomes)}")


if __name__ == "__main__":
    main()
