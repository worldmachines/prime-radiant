#!/usr/bin/env python
"""Build the Prime Radiant Almanac — the yearly reading artifact (plan §12/§10).

    uv run python scripts/build_almanac.py            # write site/almanac/index.html
    uv run python scripts/build_almanac.py --check    # fail if the file would change

**Deterministic by construction.** No model calls, no network, no clock reads.
The edition's date comes from the data (the Atlas export's ``generated`` field
and the latest ``sealed_at`` on the chain), never from ``datetime.now()``: an
almanac that changed its own dateline every time you rebuilt it would be a
dashboard wearing an almanac's clothes. Every iteration over a mapping is
explicitly sorted, so two builds from the same bytes produce the same bytes.

Inputs — all committed, all read-only
-------------------------------------
``data/ledger/registry.jsonl``
    The 68 sealed records. Chain-verified through
    :func:`prime_radiant.divergence.chain.verify_chain` before a single line of
    it is rendered; the build refuses to run on a broken chain, because an
    almanac's whole claim is that these records have not moved since sealing.
``site/atlas/data/*.json``
    The WS1 ledger tables — 117 prime movers, 1,200 tensions, 36 briefs, 352
    machines — as the Atlas exporter committed them. The DuckDB they came from
    is a derived, gitignored artifact; these exports are the durable form, so
    building from them is what makes a clean checkout reproduce this page.
``data/08_reporting/salience_atlas_series.json`` + ``salience_manifest.json``
    WS2 attention arcs. 18 machines, three of which are termination targets.
``data/08_reporting/traces/*.jsonl``
    Committed head traces, quoted by trace id.

What the page is
----------------
An almanac, not a dashboard: six sections in a reading order, front to back.
The year's position → the watchlist → the emergence calendar → the necrology to
come → the sealed record → the colophon. It carries no scores, and §VI says so.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

REPO_ROOT = Path(__file__).resolve().parents[1]

# --------------------------------------------------------------------------- #
# Input paths (relative to a root, so a fixture tree can stand in for the repo) #
# --------------------------------------------------------------------------- #

REGISTRY = Path("data/ledger/registry.jsonl")
ATTRIBUTIONS = Path("data/ledger/attributions.jsonl")
ATLAS_DATA = Path("site/atlas/data")
SALIENCE_SERIES = Path("data/08_reporting/salience_atlas_series.json")
SALIENCE_MANIFEST = Path("data/08_reporting/salience_manifest.json")
TRACES = Path("data/08_reporting/traces")
CARD_PAGES = Path("site/phase-1/cards")
OUTPUT = Path("site/almanac/index.html")

#: Files whose bytes are hashed into the colophon manifest. A reader who wants
#: to know what this edition was built from gets the digests, not a promise.
MANIFEST_INPUTS: tuple[Path, ...] = (
    REGISTRY,
    ATTRIBUTIONS,
    ATLAS_DATA / "meta.json",
    ATLAS_DATA / "briefs.json",
    ATLAS_DATA / "movers.json",
    ATLAS_DATA / "tensions.json",
    ATLAS_DATA / "machines.json",
    SALIENCE_SERIES,
    SALIENCE_MANIFEST,
)

EDITION = "first edition"
EDITION_ROMAN = "MMXXVI"
VAULT_THRESHOLD_NOTE = "plan §15.2"

# --------------------------------------------------------------------------- #
# Vocabulary the page reuses (kept here so the prose has one home)             #
# --------------------------------------------------------------------------- #

BAND_YEARS = {
    "near": (2030, 2080),
    "mid": (2080, 2200),
    "far": (2200, 2526),
    "termination": (2027, 2200),
}

BAND_REGISTER = {"near": "Seldon", "mid": "Toffler", "far": "visionary"}

#: Reader-facing band names. "near band" is the ledger's word for it; a tour
#: says how far away it is.
BAND_TITLE = {
    "near": "Within a lifetime",
    "mid": "Within a few lifetimes",
    "far": "Beyond the corpus's reach",
}

BAND_GLOSS = {
    "near": (
        "Inside the corpus's own reach. LM-Dawn cards, loading tensions and the sealed "
        "DM→LM holdouts are live material this close in, so the register that is allowed "
        "to date its claims is the honest one."
    ),
    "mid": (
        "Second-order. Every record here declares near-band candidates as formation "
        "substrate — machines standing on machines that do not exist yet. The subject at "
        "this distance is which wave breaks over which institution."
    ),
    "far": (
        "Past the corpus's edge, where extrapolation is the failure mode rather than the "
        "method. These records name the <em>function</em> a machine must serve and the "
        "pressure that calls it forth. They specify the niche and refuse the furniture."
    ),
}

#: What a binding kind means, in the appendix's own words.
BINDING_GLOSS = {
    "tension": "bound to a named tension the corpus records, with its own rupture signal",
    "prime_mover": "bound to a prime mover — a measured trend the ledger already tracks",
    "state_variable": "bound to a state variable the corpus records in card snapshots",
    "card": "bound to a specific card, whose snapshots and tensions are the series to watch",
    "candidate": "waits on another sealed record in this same ledger — a second-order dependency",
}

MODE_GLOSS = {
    "succession": "a named successor takes over its function and its lineage",
    "zombie": "dead as a project, still load-bearing as plumbing",
    "sublimation": "it succeeds so completely it stops being visible as a machine",
    "rupture": "a tension discharges and it breaks",
}

DOMAIN_GLOSS = {
    "tech": "technical substrate",
    "economy": "exchange and settlement",
    "politics": "authority and jurisdiction",
    "ecology": "land, water, metabolism",
    "culture": "memory and inheritance",
}

MOVER_CLASS_GLOSS = {
    "compounding": "doubling — accumulates until it discharges or hits its bound",
    "saturating": "approaching a declared ceiling",
    "linear": "steady accumulation, no bend recorded",
    "decaying": "falling — the quantity is being spent",
}

TENSION_PHASE_ORDER = ("latent", "loading", "rupturing", "resolved")

#: Pull-quotes. Each names a committed trace and the turn it is quoted from, so
#: a reader can replay the run that said it.
PULL_QUOTES = (
    {
        "slot": "position",
        "trace_id": "407bcc9e18bc40e98d7806d1ad36c72b",
        "turn": 2,
        "head": "prophecy",
    },
    {
        "slot": "calendar",
        "trace_id": "9492ab1702fc4fe6a88e6e55527cf79d",
        "turn": 1,
        "head": "prophecy",
    },
    {
        "slot": "necrology",
        "trace_id": "07d669a9155345299d65e6a13eed9e82",
        "turn": 1,
        "head": "query",
    },
)

#: Where the almanac's own prose ends and a quoted run's structured output
#: begins. The composer emits its sidecar in the same message.
_SIDECAR_MARKERS = ("PROPHECY SIDECAR", "PREDICTION SIDECAR", "```")

#: Both citation forms the head produces. The strict one carries a
#: ``cite_machine:`` prefix; two runs dropped it and wrote a bare, resolvable id
#: in brackets instead. Reading both is not laundering the weaker grade — the
#: record's ``source.grounding`` still records which it was, and the entry's
#: date rule is drawn dashed when it was the bare form.
_CITE_RE = re.compile(
    r"\[(?:cite_(?:machine|coupling|card):)?"
    r"((?:machine|place|path|instance|future):[^\]]+)\]"
)

#: A bare id sitting in a short, id-shaped field (a successor hint).
_BARE_ID_RE = re.compile(r"(?<![\w:./-])((?:machine|place|path|instance):[a-z][\w.-]*)")


# --------------------------------------------------------------------------- #
# Loading                                                                      #
# --------------------------------------------------------------------------- #


@dataclass
class Almanac:
    """Everything the renderer needs, loaded once and sorted."""

    root: Path
    records: list[dict[str, Any]]
    meta: dict[str, Any]
    briefs: list[dict[str, Any]]
    movers: list[dict[str, Any]]
    tensions: list[dict[str, Any]]
    machines: list[dict[str, Any]]
    salience: list[dict[str, Any]]
    salience_manifest: dict[str, Any]
    traces: dict[str, list[dict[str, Any]]]
    card_slugs: set[str]
    chain_ok: bool
    chain_count: int
    digests: list[tuple[str, str]]
    #: The attribution addendum, keyed ``(entry_id, condition_index)``. Sealed
    #: records cannot be edited, so a condition's source and binding live here.
    attributions: dict[tuple[str, int], dict[str, Any]] = field(default_factory=dict)

    machine_name: dict[str, str] = field(default_factory=dict)
    machine_line: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.machine_name = {m["id"]: m.get("name") or m["id"] for m in self.machines}
        self.machine_line = {m["id"]: (m.get("line") or "") for m in self.machines}

    def attribution(self, entry_id: str, index: int) -> dict[str, Any] | None:
        return self.attributions.get((entry_id, index))

    def grounding_note(self, entry_id: str) -> dict[str, Any] | None:
        """The bare-id resolution row for a record, if one was written."""
        return self.attributions.get((entry_id, -1))

    # -- record slices ------------------------------------------------------ #

    @property
    def emergence(self) -> list[dict[str, Any]]:
        return [r for r in self.records if r["kind"] == "emergence"]

    @property
    def terminations(self) -> list[dict[str, Any]]:
        return [r for r in self.records if r["kind"] == "termination"]

    @property
    def holdouts(self) -> list[dict[str, Any]]:
        return [r for r in self.records if r["kind"] == "prediction"]

    @property
    def slate(self) -> list[dict[str, Any]]:
        return [r for r in self.records if r["kind"] in ("emergence", "termination")]


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load(root: Path) -> Almanac:
    """Read every input, verify the chain, and refuse to build on a broken one."""
    from prime_radiant.divergence.chain import verify_chain

    registry_path = root / REGISTRY
    report = verify_chain(registry_path)
    if not report.ok:
        raise SystemExit(
            f"registry chain does not verify ({report.reason} at line "
            f"{report.first_bad_line}) — refusing to build an almanac on it"
        )

    records = [
        json.loads(line)
        for line in registry_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    records.sort(key=lambda r: r["seq"])

    atlas = root / ATLAS_DATA
    traces_dir = root / TRACES
    traces: dict[str, list[dict[str, Any]]] = {}
    if traces_dir.is_dir():
        for path in sorted(traces_dir.glob("*.jsonl")):
            traces[path.stem] = [
                json.loads(line)
                for line in path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]

    cards_dir = root / CARD_PAGES
    card_slugs = (
        {p.stem for p in cards_dir.glob("*.html")} if cards_dir.is_dir() else set()
    )

    digests: list[tuple[str, str]] = []
    for rel in MANIFEST_INPUTS:
        path = root / rel
        if path.exists():
            digests.append(
                (rel.as_posix(), hashlib.sha256(path.read_bytes()).hexdigest())
            )

    salience_manifest_path = root / SALIENCE_MANIFEST
    salience_path = root / SALIENCE_SERIES

    # The attribution addendum is optional: an almanac built before it existed
    # still renders, it just prints its watchlist without sources.
    attributions: dict[tuple[str, int], dict[str, Any]] = {}
    attributions_path = root / ATTRIBUTIONS
    if attributions_path.exists():
        for line in attributions_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            attributions[(str(row["entry_id"]), int(row["condition_index"]))] = row

    return Almanac(
        root=root,
        records=records,
        meta=_read_json(atlas / "meta.json"),
        briefs=_read_json(atlas / "briefs.json"),
        movers=_read_json(atlas / "movers.json"),
        tensions=_read_json(atlas / "tensions.json"),
        machines=_read_json(atlas / "machines.json"),
        salience=_read_json(salience_path) if salience_path.exists() else [],
        salience_manifest=(
            _read_json(salience_manifest_path)
            if salience_manifest_path.exists()
            else {}
        ),
        traces=traces,
        card_slugs=card_slugs,
        chain_ok=report.ok,
        chain_count=report.count,
        digests=digests,
        attributions=attributions,
    )


# --------------------------------------------------------------------------- #
# Small helpers                                                                #
# --------------------------------------------------------------------------- #


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def band_of(record: Mapping[str, Any]) -> str:
    return str((record.get("source") or {}).get("band") or "")


def grounding_of(record: Mapping[str, Any]) -> str:
    return str((record.get("source") or {}).get("grounding") or "")


def window_of(record: Mapping[str, Any]) -> tuple[int | None, int | None]:
    window = record.get("window") or {}
    opens, closes = window.get("opens_by"), window.get("closes_by")
    return (
        opens if isinstance(opens, int) else None,
        closes if isinstance(closes, int) else None,
    )


def window_label(record: Mapping[str, Any]) -> str:
    opens, closes = window_of(record)
    if opens and closes:
        return f"{opens}–{closes}"
    if opens:
        return str(opens)
    return str(record.get("horizon_year") or "")


def order_key(record: Mapping[str, Any]) -> tuple[int, int, str]:
    opens, closes = window_of(record)
    return (opens or 9999, closes or 9999, record["entry_id"])


def card_slug(card_id: str) -> str:
    return card_id.split(":", 1)[1] if ":" in card_id else card_id


def short_id(card_id: str) -> str:
    return card_slug(card_id)


def sig(value: float, places: int = 2) -> str:
    """A number that reads like a number, not like a float."""
    text = f"{value:.{places}f}".rstrip("0").rstrip(".")
    return text or "0"


_BOLD_RE = re.compile(r"\*\*(.+?)\*\*", re.S)
_CODE_RE = re.compile(r"`([^`\n]+)`")


def _markdown_lite(escaped: str) -> str:
    """``**bold**`` and ```code``` only, applied to already-escaped text."""
    escaped = _BOLD_RE.sub(r"<strong>\1</strong>", escaped)
    return _CODE_RE.sub(r"<code>\1</code>", escaped)


class Linker:
    """Card ids → links, but only where a card page actually exists.

    A dead link in an almanac is worse than a plain id: the id is at least
    honest about being a reference into a corpus you may not have.
    """

    def __init__(self, alm: Almanac) -> None:
        self.slugs = alm.card_slugs
        self.names = alm.machine_name

    def name(self, card_id: str) -> str:
        return self.names.get(card_id, short_id(card_id))

    #: Prefixes the corpus uses for things a card page could exist for. A
    #: ``cite_machine`` marker occasionally points at a sealed slate entry
    #: instead; that is a reference, not a card, and is set as plain text.
    CARD_PREFIXES = ("machine:", "place:", "path:", "instance:")

    def card(self, card_id: str, *, label: str | None = None, cls: str = "") -> str:
        text = esc(label if label is not None else short_id(card_id))
        classes = f"alm-cardref {cls}".strip()
        if not card_id.startswith(self.CARD_PREFIXES):
            return f'<span class="{classes} alm-cardref--nopage">{esc(card_id)}</span>'
        slug = card_slug(card_id)
        if slug in self.slugs:
            return (
                f'<a class="{classes}" href="/phase-1/cards/{esc(slug)}.html" '
                f'title="{esc(self.name(card_id))}">{text}</a>'
            )
        return (
            f'<span class="{classes} alm-cardref--nopage" '
            f'title="{esc(self.name(card_id))} — no card page in this edition">{text}</span>'
        )

    def bare(self, text: str) -> str:
        """Short id-shaped fields: link any bare card id, escape the rest."""
        out: list[str] = []
        cursor = 0
        for match in _BARE_ID_RE.finditer(text):
            out.append(esc(text[cursor : match.start()]))
            out.append(self.card(match.group(1)))
            cursor = match.end()
        out.append(esc(text[cursor:]))
        return "".join(out)

    def prose(self, text: str, *, cites: bool = True) -> str:
        """Escape prose, set its markers, and honour the head's light markdown.

        The composer writes ``**emphasis**`` and ``` `identifiers` ``` because it
        was answering in a chat channel. Printing the asterisks would be a
        transcription error, not fidelity, so the two marks it actually uses are
        set as type. Nothing else is interpreted.
        """
        out: list[str] = []
        cursor = 0
        for match in _CITE_RE.finditer(text):
            out.append(_markdown_lite(esc(text[cursor : match.start()])))
            if cites:
                target = match.group(1).split(",")[0].strip()
                target = target.replace("machine:machine:", "machine:")
                out.append(self.card(target, cls="alm-cite"))
            cursor = match.end()
        out.append(_markdown_lite(esc(text[cursor:])))
        rendered = "".join(out)
        if not cites:
            # A marker lifted out of the line leaves its space behind, and the
            # comma it sat in front of should not float.
            rendered = re.sub(r"[ \t]+([,.;:!?])", r"\1", rendered)
            rendered = re.sub(r"[ \t]{2,}", " ", rendered)
        return rendered.replace("\n\n", "</p><p>").replace("\n", "<br>")


# --------------------------------------------------------------------------- #
# The ephemeris — one instrument, drawn at two scales                          #
# --------------------------------------------------------------------------- #

#: Piecewise year→x. The near band gets nine times the room per year that the
#: far band does, and the axis says so out loud: a chart that compresses its
#: own scale has to declare the projection, the same way a sea chart does.
SEGMENTS: tuple[tuple[int, int, float, float], ...] = (
    (2026, 2080, 64.0, 604.0),
    (2080, 2200, 604.0, 884.0),
    (2200, 2530, 884.0, 1184.0),
)
EPH_WIDTH = 1200.0

#: Lane geometry. ``MAX_LANE_HEIGHT`` is the height one half of the ephemeris
#: is allowed to grow to before lanes start sharing the space more tightly; the
#: pitch floor keeps a lane a visible hairline rather than nothing.
MAX_LANE_PITCH = 5.0
MIN_LANE_PITCH = 1.2
MAX_LANE_HEIGHT = 230.0


def px_per_year(segment: tuple[int, int, float, float]) -> float:
    y0, y1, x0, x1 = segment
    return (x1 - x0) / (y1 - y0)


def compression_ratio() -> float:
    """How much more room a near year gets than a far one. Stated, not guessed."""
    return px_per_year(SEGMENTS[0]) / px_per_year(SEGMENTS[-1])


def year_to_x(year: float) -> float:
    if year <= SEGMENTS[0][0]:
        return SEGMENTS[0][2]
    for y0, y1, x0, x1 in SEGMENTS:
        if year <= y1:
            return x0 + (year - y0) * (x1 - x0) / (y1 - y0)
    return SEGMENTS[-1][3]


def pack(bars: Sequence[tuple[float, float, str]], gap: float = 7.0) -> tuple[dict[str, int], int]:
    """Greedy row assignment in *pixel* space, so compressed bands don't collide."""
    ends: list[float] = []
    rows: dict[str, int] = {}
    for x0, x1, key in sorted(bars, key=lambda b: (b[0], b[1], b[2])):
        for index, last in enumerate(ends):
            if x0 - gap > last:
                ends[index] = x1
                rows[key] = index
                break
        else:
            ends.append(x1)
            rows[key] = len(ends) - 1
    return rows, len(ends)


def _bars(records: Iterable[Mapping[str, Any]]) -> list[tuple[float, float, str]]:
    out = []
    for record in records:
        opens, closes = window_of(record)
        if opens is None:
            continue
        x0 = year_to_x(opens)
        x1 = year_to_x(closes if closes else opens + 1)
        out.append((x0, max(x1, x0 + 2.0), record["entry_id"]))
    return out


def eph_title(record: Mapping[str, Any]) -> str:
    """What a bar says when you point at it."""
    name = str(record.get("label") or "").strip()
    if not name:
        name = short_id(str(record.get("entry_id") or ""))
    window = window_label(record)
    return f"{name} · {window}" if window else name


def ephemeris(
    alm: Almanac,
    *,
    above: Sequence[Mapping[str, Any]],
    below: Sequence[Mapping[str, Any]],
    lit: bool = False,
    axis: bool = True,
    label: str = "",
    link: bool = True,
) -> str:
    """The signature instrument: sealed windows on a declared, compressed axis.

    Nothing on it is lit, because nothing is armed. That is the drawing's whole
    argument, and the reader's position marker is the only cyan on the page's
    largest object.

    Every bar is also the record it stands for: it carries the record's name as
    a tooltip and jumps to its entry when clicked, which turns the map of the
    tour into a way of taking it. The links are held out of the accessibility
    tree — the ``role="img"`` on the drawing already prunes them — because each
    one is duplicated by a real text link in the calendar or the census, and 300
    unlabelled tab stops in a chart is not an affordance.
    """
    rows_a, n_a = pack(_bars(above))
    rows_b, n_b = pack(_bars(below))
    titles = {
        str(record["entry_id"]): eph_title(record)
        for record in (*above, *below)
        if record.get("entry_id")
    }
    # Adaptive pitch. At the first edition's ~20 termination windows a 5px lane
    # pitch is right. The full necrology puts 200-plus death windows below the
    # axis, nearly all of them overlapping in 2030–2100, so the greedy packer
    # returns one lane per record and a fixed pitch would draw a 1,200px wall.
    # Shrinking the pitch to fit a declared height turns that from a broken
    # chart into the correct one: at this density the instrument is a texture
    # showing *where the deaths cluster*, which is the thing worth seeing.
    lanes = max(n_a, n_b, 1)
    pitch = max(MIN_LANE_PITCH, min(MAX_LANE_PITCH, MAX_LANE_HEIGHT / lanes))
    # Hairline lanes need a hairline stroke or adjacent bars merge into a block.
    bar_w = 2.0 if pitch >= 3.5 else 1.0
    top_h = max(n_a, 1) * pitch
    bot_h = max(n_b, 1) * pitch
    axis_y = 30.0 + top_h
    # The year scale hangs below every bar, not through them: an axis drawn
    # across its own data is a chart arguing with itself.
    scale_y = axis_y + bot_h + (22.0 if axis else 6.0)
    height = scale_y + (34.0 if axis else 4.0)
    stroke = "var(--ink-mute)" if lit else "var(--ink-faint)"

    parts: list[str] = [
        f'<svg class="alm-eph" viewBox="0 0 {EPH_WIDTH:.0f} {height:.0f}" '
        f'role="img" aria-label="{esc(label)}">'
    ]

    # Graticule: band divisions, drawn as century lines are on the Atlas.
    for year in (2080, 2200):
        x = year_to_x(year)
        parts.append(
            f'<line x1="{x:.1f}" y1="14" x2="{x:.1f}" y2="{scale_y:.1f}" '
            f'stroke="var(--graticule-major)" stroke-width="1"/>'
        )

    # A wider, invisible companion stroke makes a hairline bar clickable — but
    # only where the lanes are far enough apart that it cannot steal a
    # neighbour's click. At necrology density the bars are 1.2px apart and the
    # alphabetical census is the finding aid, not the chart.
    hit_w = pitch - 0.4 if pitch >= 3.0 else 0.0

    def bar(x0: float, x1: float, key: str, y: float, dash: str) -> str:
        line = (
            f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" '
            f'stroke="{stroke}" stroke-width="{bar_w:.1f}"{dash}/>'
        )
        if not link:
            return line
        hit = (
            f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" '
            f'stroke="transparent" stroke-width="{hit_w:.1f}"/>'
            if hit_w
            else ""
        )
        return (
            f'<a class="alm-eph__mark" href="#{esc(key)}" tabindex="-1">'
            f"<title>{esc(titles.get(key, key))}</title>{hit}{line}</a>"
        )

    for x0, x1, key in sorted(_bars(above), key=lambda b: b[2]):
        parts.append(bar(x0, x1, key, axis_y - 8.0 - rows_a[key] * pitch, ""))
    for x0, x1, key in sorted(_bars(below), key=lambda b: b[2]):
        parts.append(
            bar(x0, x1, key, axis_y + 8.0 + rows_b[key] * pitch, ' stroke-dasharray="3 2"')
        )

    parts.append(
        f'<line x1="40" y1="{axis_y:.1f}" x2="{EPH_WIDTH - 16:.1f}" y2="{axis_y:.1f}" '
        f'stroke="var(--rule-strong)" stroke-width="1"/>'
    )

    if axis:
        parts.append(
            f'<line x1="40" y1="{scale_y:.1f}" x2="{EPH_WIDTH - 16:.1f}" '
            f'y2="{scale_y:.1f}" stroke="var(--rule)" stroke-width="1"/>'
        )
        for year in (2050, 2080, 2150, 2200, 2300, 2400, 2500):
            x = year_to_x(year)
            parts.append(
                f'<line x1="{x:.1f}" y1="{scale_y - 4:.1f}" x2="{x:.1f}" '
                f'y2="{scale_y:.1f}" stroke="var(--rule-strong)" stroke-width="1"/>'
            )
            parts.append(
                f'<text class="alm-eph__tick" x="{x:.1f}" y="{scale_y + 13:.1f}" '
                f'text-anchor="middle">{year}</text>'
            )
        # The projection statement — px per year in each segment, printed on the
        # scale itself the way a chart declares its projection.
        for (y0, y1, x0, x1), name in zip(SEGMENTS, ("near", "mid", "far")):
            per = (x1 - x0) / (y1 - y0)
            parts.append(
                f'<text class="alm-eph__scale" x="{(x0 + x1) / 2:.1f}" '
                f'y="{scale_y + 27:.1f}" text-anchor="middle">'
                f"{esc(name)} · {sig(per)} px/yr</text>"
            )

    # The reader's position: 2026, and the only lit mark on the drawing.
    x_now = year_to_x(2026)
    parts.append(
        f'<line x1="{x_now:.1f}" y1="10" x2="{x_now:.1f}" y2="{scale_y:.1f}" '
        f'stroke="var(--dm-day)" stroke-width="1.5"/>'
    )
    parts.append(
        f'<text class="alm-eph__now" x="{x_now - 6:.1f}" y="16" text-anchor="end">'
        f"2026</text>"
    )
    parts.append("</svg>")
    return "".join(parts)


# --------------------------------------------------------------------------- #
# Glyphs — line-work carrying meaning, per the house provenance rule           #
# --------------------------------------------------------------------------- #

MOVER_GLYPH = {
    "compounding": "M1 11 C 9 11, 17 9, 27 1",
    "saturating": "M1 11 C 9 11, 12 2, 27 2",
    "linear": "M1 11 L 27 2",
    "decaying": "M1 2 C 9 2, 12 11, 27 11",
}


def mover_glyph(cls: str) -> str:
    path = MOVER_GLYPH.get(cls)
    if not path:
        return ""
    return (
        f'<svg class="alm-glyph" viewBox="0 0 28 12" aria-hidden="true">'
        f'<path d="{path}" fill="none" stroke="currentColor" stroke-width="1.25"/></svg>'
    )


MODE_GLYPH = {
    # succession: one solid run hands off to another
    "succession": '<path d="M1 6 H13" /><path d="M19 6 H31" /><path d="M13 6 l4 -3 v6 z" fill="currentColor" stroke="none"/>',
    # zombie: the line keeps going, but dashed — dead, still bearing load
    "zombie": '<path d="M1 6 H14" /><path d="M14 6 H31" stroke-dasharray="2 2.5"/>',
    # sublimation: it does not stop, it stops being visible
    "sublimation": '<path d="M1 6 H12" /><path d="M12 6 H21" opacity="0.55"/><path d="M21 6 H31" opacity="0.22"/>',
    # rupture: a break, and the ends do not meet
    "rupture": '<path d="M1 6 H12" /><path d="M13 2 L17 10" /><path d="M20 6 H31" />',
}


def mode_glyph(mode: str) -> str:
    path = MODE_GLYPH.get(mode)
    if not path:
        return ""
    return (
        f'<svg class="alm-glyph alm-glyph--mode" viewBox="0 0 32 12" aria-hidden="true" '
        f'fill="none" stroke="currentColor" stroke-width="1.25">{path}</svg>'
    )


def trigger_box(armed: bool) -> str:
    """An unlit condition. Fill is reserved for conditions the corpus can vouch
    are holding — which, in this edition, is none of them."""
    fill = "var(--dm-day)" if armed else "none"
    return (
        f'<svg class="alm-box" viewBox="0 0 10 10" aria-hidden="true">'
        f'<rect x="1" y="1" width="8" height="8" fill="{fill}" '
        f'stroke="var(--ink-mute)" stroke-width="1"/></svg>'
    )


def sparkline(points: Sequence[Sequence[float]], width: float = 92.0, height: float = 22.0) -> str:
    """Attention arc for a machine the system expects to die."""
    if len(points) < 2:
        return ""
    years = [p[0] for p in points]
    values = [p[2] for p in points]
    y0, y1 = min(years), max(years)
    v0, v1 = min(values), max(values)
    span = (y1 - y0) or 1
    height_span = (v1 - v0) or 1
    coords = [
        f"{2 + (y - y0) / span * (width - 4):.1f},"
        f"{height - 3 - (v - v0) / height_span * (height - 6):.1f}"
        for y, v in zip(years, values)
    ]
    return (
        f'<svg class="alm-spark" viewBox="0 0 {width:.0f} {height:.0f}" role="img" '
        f'aria-label="Wikipedia attention {y0:.0f} to {y1:.0f}">'
        f'<polyline points="{" ".join(coords)}" fill="none" stroke="var(--ink-mute)" '
        f'stroke-width="1"/>'
        f'<circle cx="{coords[-1].split(",")[0]}" cy="{coords[-1].split(",")[1]}" r="1.8" '
        f'fill="var(--dm-day)"/></svg>'
    )


# --------------------------------------------------------------------------- #
# Derivations                                                                  #
# --------------------------------------------------------------------------- #


def slate_prime_movers(alm: Almanac) -> list[dict[str, Any]]:
    """The integrable quantities the slate actually stood on, deduped by id."""
    seen: dict[str, dict[str, Any]] = {}
    users: Counter[str] = Counter()
    for record in alm.slate:
        for mover in record["sidecar"].get("prime_movers") or []:
            seen.setdefault(mover["id"], mover)
            users[mover["id"]] += 1
    out = []
    for mover_id in sorted(seen):
        mover = dict(seen[mover_id])
        mover["records"] = users[mover_id]
        out.append(mover)
    out.sort(key=lambda m: (-len(m.get("machine_ids") or []), m["id"]))
    return out


def slate_tensions(alm: Almanac) -> list[dict[str, Any]]:
    """Tensions the slate stood on, with a count of how many records each carries."""
    seen: dict[str, dict[str, Any]] = {}
    users: Counter[str] = Counter()
    for record in alm.slate:
        for tension in record["sidecar"].get("tensions") or []:
            seen.setdefault(tension["id"], tension)
            users[tension["id"]] += 1
    out = []
    for tension_id in sorted(seen):
        tension = dict(seen[tension_id])
        tension["records"] = users[tension_id]
        out.append(tension)
    return out


def trigger_census(alm: Almanac) -> dict[str, Any]:
    total = vouched = armed = 0
    by_voucher: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in alm.slate:
        for trigger in record.get("triggers") or []:
            total += 1
            if trigger.get("armed"):
                armed += 1
            voucher = trigger.get("vouched_by")
            if voucher:
                vouched += 1
                by_voucher[str(voucher)].append(
                    {**trigger, "entry_id": record["entry_id"], "label": record.get("label")}
                )
    movers = {k: v for k, v in by_voucher.items() if k.startswith("prime_mover:")}
    tensions = {k: v for k, v in by_voucher.items() if k.startswith("brief_trigger:")}
    return {
        "total": total,
        "vouched": vouched,
        "armed": armed,
        "unvouched": total - vouched,
        "by_mover": movers,
        "by_tension": tensions,
    }


def attribution_census(alm: Almanac) -> dict[str, Any]:
    """Counts for the appendix: bound vs external, and by what."""
    by_kind: Counter[str] = Counter()
    watchers: dict[str, tuple[int, list[str]]] = {}
    total = bound = external = 0
    for row in alm.attributions.values():
        if row.get("row_type") == "grounding":
            continue
        total += 1
        binding = row.get("binding")
        if binding:
            bound += 1
            by_kind[str(binding.get("kind"))] += 1
        else:
            external += 1
            watcher = row.get("watcher") or {}
            name = str(watcher.get("series_class") or "unclassified")
            count, examples = watchers.get(name, (0, list(watcher.get("examples") or [])))
            watchers[name] = (count + 1, examples)
    return {
        "total": total,
        "bound": bound,
        "external": external,
        "by_kind": dict(by_kind.most_common()),
        "watchers": sorted(
            ((name, count, examples) for name, (count, examples) in watchers.items()),
            key=lambda row: (-row[1], row[0]),
        ),
    }


def lineage_forest(alm: Almanac) -> tuple[list[str], dict[str, list[str]], dict[str, dict]]:
    """Roots, parent→children, and the record index — the slate's inner graph."""
    index = {r["entry_id"]: r for r in alm.emergence}
    children: dict[str, list[str]] = defaultdict(list)
    has_parent: set[str] = set()
    for entry_id in sorted(index):
        for ref in index[entry_id].get("formed_on") or []:
            if ref.startswith("candidate:"):
                parent = ref[len("candidate:") :]
                if parent in index:
                    children[parent].append(entry_id)
                    has_parent.add(entry_id)
    for parent in children:
        children[parent].sort()
    roots = sorted(e for e in index if e not in has_parent and e in children)
    return roots, dict(children), index


#: Reading order, as the rail and the cross-references both use it. One tuple
#: per station: the section's anchor, its numeral, the name it is called by, and
#: the abbreviation the narrow rail falls back to.
SECTIONS: tuple[tuple[str, str, str, str], ...] = (
    ("calendar", "I", "What arrives", "arrives"),
    ("lineages", "II", "The descents", "descents"),
    ("necrology", "III", "What ends", "ends"),
    ("record", "IV", "The record", "record"),
    ("appendix", "A", "The instrument", "instrument"),
    ("colophon", "B", "Colophon", "colophon"),
)

#: Which section each kind of record is printed in. A record is rendered in
#: exactly one of them; everywhere else it is a cross-reference.
SECTION_OF_KIND = {
    "emergence": "calendar",
    "termination": "necrology",
    "prediction": "record",
}

NUMERAL_OF_SECTION = {anchor: numeral for anchor, numeral, _, _ in SECTIONS}


def initial_of(name: str) -> str:
    """The letter a census entry files under. Non-alphabetic names file under #."""
    for char in name:
        if char.isalpha():
            return char.upper()
    return "#"


def letter_anchor(letter: str) -> str:
    return f"census-{letter.lower()}" if letter != "#" else "census-other"


def census_groups(alm: Almanac, linker: Linker) -> list[tuple[str, list[dict[str, Any]]]]:
    """The necrology's alphabetical index, grouped by initial.

    Only letters that have an entry get a group — and therefore only they get a
    link in the A–Z bar. A jump bar with dead letters in it is a bar that lies
    about the census.
    """
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in alm.terminations:
        name = linker.name(str(record.get("target_card_id") or ""))
        buckets[initial_of(name)].append(record)
    for letter in buckets:
        buckets[letter].sort(
            key=lambda r: (
                linker.name(str(r.get("target_card_id") or "")).lower(),
                r["entry_id"],
            )
        )
    return [(letter, buckets[letter]) for letter in sorted(buckets)]


@dataclass
class Crossrefs:
    """The page's own citation graph, resolved once before anything renders.

    Every internal link the almanac prints is drawn from this index, which is
    what lets the build promise there are no dead ones: an anchor is emitted
    only for a record the same index knows will be rendered, under the id that
    record will carry. It also runs backwards — ``substrate_for`` and
    ``stands_on`` are the inverses of ``formed_on`` — so an entry can say where
    else it is spoken about, and the reader can walk the graph either way.
    """

    section: dict[str, str] = field(default_factory=dict)
    label: dict[str, str] = field(default_factory=dict)
    window: dict[str, str] = field(default_factory=dict)
    #: card id → the termination record that ends it
    ends_at: dict[str, str] = field(default_factory=dict)
    #: card id → emergence records that declare it as formation substrate
    substrate_for: dict[str, list[str]] = field(default_factory=dict)
    #: emergence entry → emergence records that name it as a hypothetical parent
    stands_on: dict[str, list[str]] = field(default_factory=dict)
    #: entry → the descent walks it appears in, by root entry id
    chains: dict[str, list[str]] = field(default_factory=dict)
    #: entries with at least one vouched condition on the appendix watchlist
    watchlist: set[str] = field(default_factory=set)
    #: entries printed a second time in the appendix's nearest-windows block
    nearest: set[str] = field(default_factory=set)
    #: termination entry → the census letter group it files under
    letter: dict[str, str] = field(default_factory=dict)

    def numeral(self, entry_id: str) -> str:
        return NUMERAL_OF_SECTION.get(self.section.get(entry_id, ""), "")

    def known(self, entry_id: str) -> bool:
        return entry_id in self.section


def descent_anchor(root_id: str) -> str:
    return f"descent-{root_id}"


def crossrefs(alm: Almanac, linker: Linker, census: Mapping[str, Any]) -> Crossrefs:
    refs = Crossrefs()
    for record in alm.records:
        entry_id = str(record["entry_id"])
        refs.section[entry_id] = SECTION_OF_KIND.get(str(record["kind"]), "")
        target = str(record.get("target_card_id") or "")
        refs.label[entry_id] = str(
            record.get("label")
            or (linker.name(target) if target else "")
            or short_id(entry_id)
        )
        refs.window[entry_id] = window_label(record) or str(
            record.get("review_date") or ""
        )
        if record["kind"] == "termination" and target:
            refs.ends_at.setdefault(target, entry_id)

    substrate: dict[str, list[str]] = defaultdict(list)
    stands_on: dict[str, list[str]] = defaultdict(list)
    for record in sorted(alm.emergence, key=order_key):
        entry_id = str(record["entry_id"])
        for ref in record.get("formed_on") or []:
            if ref.startswith("candidate:"):
                parent = ref[len("candidate:") :]
                if parent in refs.section:
                    stands_on[parent].append(entry_id)
            else:
                substrate[ref].append(entry_id)
    refs.substrate_for = {k: v for k, v in sorted(substrate.items())}
    refs.stands_on = {k: v for k, v in sorted(stands_on.items())}

    roots, children, _ = lineage_forest(alm)
    chains: dict[str, list[str]] = defaultdict(list)
    for root in roots:
        seen: set[str] = set()
        stack = [root]
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            stack.extend(children.get(node, []))
        for node in sorted(seen):
            chains[node].append(root)
    refs.chains = {k: v for k, v in sorted(chains.items())}

    for group in (census["by_mover"], census["by_tension"]):
        for triggers in group.values():
            for trigger in triggers:
                refs.watchlist.add(str(trigger["entry_id"]))
    refs.nearest = {str(r["entry_id"]) for r in sorted(alm.slate, key=order_key)[:6]}

    for letter, group in census_groups(alm, linker):
        for record in group:
            refs.letter[str(record["entry_id"])] = letter_anchor(letter)
    return refs


def top_brief_per_era(alm: Almanac) -> list[dict[str, Any]]:
    best: dict[str, dict[str, Any]] = {}
    for brief in sorted(alm.briefs, key=lambda b: (b["rank"], b["id"])):
        era = brief["era"]
        if era not in best:
            best[era] = brief
    return [best[era] for era in ("MM", "DM", "LM") if era in best]


def parse_brief_id(brief_id: str) -> tuple[str, str, str]:
    parts = brief_id.split(":")
    if len(parts) >= 4:
        return parts[1], parts[2], parts[3]
    return "", brief_id, ""


def brief_users(alm: Almanac) -> Counter[str]:
    return Counter(
        str((r.get("source") or {}).get("brief_id") or "") for r in alm.slate
    )


def pull_quote(alm: Almanac, slot: str) -> dict[str, Any] | None:
    """First paragraph of a named turn in a committed trace. No paraphrase."""
    spec = next((q for q in PULL_QUOTES if q["slot"] == slot), None)
    if spec is None:
        return None
    rows = alm.traces.get(spec["trace_id"])
    if not rows:
        return None
    meta = rows[0]
    body = ""
    for row in rows:
        if row.get("record") == "assistant" and row.get("turn") == spec["turn"]:
            body = str(row.get("content") or "")
            break
    if not body:
        return None
    cut = len(body)
    for marker in _SIDECAR_MARKERS:
        found = body.find(marker)
        if found != -1:
            cut = min(cut, found)
    text = body[:cut].strip()
    paragraph = text.split("\n\n")[0].strip()
    cards: list[str] = []
    for match in _CITE_RE.finditer(paragraph):
        target = match.group(1).split(",")[0].strip().replace("machine:machine:", "machine:")
        if target not in cards:
            cards.append(target)
    return {
        "text": paragraph,
        "cards": cards,
        "trace_id": spec["trace_id"],
        "head": meta.get("head") or spec["head"],
        "question": meta.get("question") or "",
        "model": meta.get("model") or "",
    }


# --------------------------------------------------------------------------- #
# Rendering — shared pieces                                                    #
# --------------------------------------------------------------------------- #


def section_head(number: str, title: str, gloss: str, *, anchor: str) -> str:
    return (
        f'<header class="alm-sec__head">'
        f'<p class="alm-sec__num">§&#8202;{esc(number)}</p>'
        f'<h2 class="alm-sec__title" id="{esc(anchor)}-h">{esc(title)}</h2>'
        f'<p class="alm-sec__gloss">{gloss}</p>'
        f"</header>"
    )


def xref(numeral: str, href: str, text: str, *, title: str = "") -> str:
    """A cross-reference, carrying the section it lands in.

    The book already numbers its parts, so a link that says <em>III</em> before
    its label tells the reader where they are about to be sent — which is the
    difference between a cross-reference and a trapdoor.
    """
    attrs = f' title="{esc(title)}"' if title else ""
    mark = f'<span class="alm-xref__sec">{esc(numeral)}</span>' if numeral else ""
    return f'<a class="alm-xref" href="#{esc(href)}"{attrs}>{mark}{esc(text)}</a>'


def jump_bar(items: Sequence[tuple[str, str]], *, key: str, label: str, cls: str = "") -> str:
    """A row of in-section jumps. Only ever built from anchors that exist."""
    if not items:
        return ""
    links = "".join(
        f'<a class="alm-jump__to" href="#{esc(href)}">{text}</a>' for href, text in items
    )
    classes = f"alm-jump {cls}".strip()
    return (
        f'<nav class="{classes}" aria-label="{esc(label)}">'
        f'<span class="alm-jump__key">{esc(key)}</span>{links}</nav>'
    )


def appears_in(entry_id: str, refs: Crossrefs, *, limit: int = 3) -> str:
    """Where else on this page this record is spoken about.

    The forward links (a descent naming a candidate, an entry naming its
    substrate) were always there. Without the reverse the reader could only
    walk the graph downhill, which is half a graph.
    """
    links: list[str] = []
    for root in refs.chains.get(entry_id, [])[:limit]:
        links.append(
            xref(
                "II",
                descent_anchor(root),
                f"descent from {refs.label.get(root, short_id(root))}",
                title="the formation chain this record is a step in",
            )
        )
    for child in refs.stands_on.get(entry_id, [])[:limit]:
        links.append(
            xref(
                "I",
                child,
                f"{refs.label.get(child, short_id(child))} stands on it",
                title="a later arrival that names this record as substrate",
            )
        )
    letter = refs.letter.get(entry_id)
    if letter:
        links.append(
            xref("III", letter, "census", title="this machine in the alphabetical census")
        )
    if entry_id in refs.watchlist:
        links.append(
            xref("A", "watch-movers", "watchlist", title="its conditions, with their sources")
        )
    if entry_id in refs.nearest:
        links.append(
            xref("A", "watch-nearest", "condition by condition", title="printed again in full in the appendix")
        )
    if not links:
        return ""
    return (
        '<p class="alm-entry__xrefs"><span class="alm-key">also appears in</span>'
        + "".join(links)
        + "</p>"
    )


def ends_at_link(card_id: str, refs: Crossrefs) -> str:
    """A card that the necrology condemns, linked to the record that condemns it."""
    entry_id = refs.ends_at.get(card_id)
    if not entry_id:
        return ""
    return xref(
        "III",
        entry_id,
        f"ends {refs.window.get(entry_id, '')}".strip(),
        title=f"{refs.label.get(entry_id, '')} — its termination record",
    )


def substrate_links(card_id: str, refs: Crossrefs, *, limit: int = 4) -> list[str]:
    """The arrivals that stand on a given card."""
    return [
        xref(
            "I",
            entry_id,
            refs.label.get(entry_id, short_id(entry_id)),
            title="an arrival that declares this machine as formation substrate",
        )
        for entry_id in refs.substrate_for.get(card_id, [])[:limit]
    ]


def quote_block(quote: Mapping[str, Any] | None, linker: Linker, *, verse: bool = False) -> str:
    """A run, quoted, with its apparatus underneath.

    Verse is set clean: the composer's markers sit at line ends, where a chip
    would break the measure, and the cited cards read perfectly well from the
    source note. Prose keeps its markers inline, because there a marker often
    stands where the sentence's noun belongs — lift it out and the sentence
    loses its subject mid-clause. Either way the cards are listed below, which
    is what makes the quotation checkable.
    """
    if not quote:
        return ""
    body = linker.prose(quote["text"], cites=not verse)
    cls = "alm-quote alm-quote--verse" if verse else "alm-quote"
    cards = quote.get("cards") or []
    cards_html = (
        '<span class="alm-quote__cards"><span class="alm-key">on</span>'
        + " ".join(linker.card(card) for card in cards)
        + "</span>"
        if cards
        else ""
    )
    return (
        f'<figure class="{cls}">'
        f"<blockquote><p>{body}</p></blockquote>"
        f'<figcaption><span class="alm-quote__line">'
        f'<span class="alm-quote__head">{esc(quote["head"])} head</span>'
        f'<span class="alm-quote__q">&ldquo;{esc(quote["question"])}&rdquo;</span>'
        f'<span class="alm-quote__trace">trace {esc(quote["trace_id"])}</span></span>'
        f"{cards_html}</figcaption></figure>"
    )


def formed_on_list(
    record: Mapping[str, Any],
    linker: Linker,
    index: Mapping[str, Any],
    refs: Crossrefs | None = None,
) -> str:
    """Real parents solid, hypothetical parents dashed. Line style is the tell.

    A real parent that the necrology also condemns carries its ending beside
    it, because a machine descending from a machine with a death window is the
    tour's whole argument and the reader should be able to step straight to it.
    """
    items: list[str] = []
    for ref in record.get("formed_on") or []:
        if ref.startswith("candidate:"):
            target = ref[len("candidate:") :]
            parent = index.get(target)
            if parent is None:
                # A candidate the slate never sealed. Printing a link to it
                # would be a dead anchor dressed as a lineage.
                items.append(
                    f'<span class="alm-parent alm-parent--candidate '
                    f'alm-parent--unsealed" title="named as substrate but not '
                    f'sealed in this edition">{esc(short_id(target))}</span>'
                )
                continue
            items.append(
                f'<a class="alm-parent alm-parent--candidate" href="#{esc(target)}">'
                f"{esc(parent.get('label') or short_id(target))}</a>"
            )
        else:
            ends = ends_at_link(ref, refs) if refs else ""
            items.append(
                f'<span class="alm-parent alm-parent--card">{linker.card(ref)}{ends}</span>'
            )
    if not items:
        return ""
    return (
        '<p class="alm-entry__forms"><span class="alm-key">born from</span>'
        + "".join(items)
        + "</p>"
    )


def trigger_rows(
    record: Mapping[str, Any], linker: Linker, alm: Almanac | None = None
) -> str:
    """Conditions, each with its provenance.

    Before the attribution addendum a condition the seal could not vouch for
    printed as ``not corpus-backed`` and stopped there — a dead end for the
    reader. Now the unvouched ones carry either the corpus quantity they bind
    to or the named class of series that could watch them.
    """
    triggers = record.get("triggers") or []
    if not triggers:
        return ""
    rows = []
    for index, trigger in enumerate(triggers):
        armed = bool(trigger.get("armed"))
        voucher = trigger.get("vouched_by")
        if voucher:
            source_html = (
                f'<span class="alm-trig__vouch">vouched &middot; '
                f'{esc(str(voucher).split(":", 1)[-1])}</span>'
            )
        else:
            source_html = attribution_chip(alm, str(record.get("entry_id") or ""), index)
        threshold = trigger.get("threshold")
        threshold_html = (
            f'<span class="alm-trig__thresh">{linker.prose(str(threshold))}</span>'
            if threshold
            else ""
        )
        rows.append(
            f'<li class="alm-trig">{trigger_box(armed)}'
            f'<span class="alm-trig__sig">{linker.prose(str(trigger.get("signal") or ""))}</span>'
            f"{threshold_html}{source_html}</li>"
        )
    return '<ul class="alm-trigs">' + "".join(rows) + "</ul>"


def attribution_chip(alm: Almanac | None, entry_id: str, index: int) -> str:
    """The addendum's finding for one condition, as a chip."""
    row = alm.attribution(entry_id, index) if alm else None
    if row is None:
        return '<span class="alm-trig__vouch alm-trig__vouch--none">not corpus-backed</span>'
    binding = row.get("binding")
    if binding:
        ref = str(binding.get("ref") or "")
        return (
            f'<span class="alm-trig__bind" title="{esc(str(binding.get("why") or ""))}">'
            f'bound &middot; {esc(short_id(ref) or ref)}</span>'
        )
    watcher = row.get("watcher") or {}
    return (
        f'<span class="alm-trig__ext" '
        f'title="{esc(", ".join(watcher.get("examples") or []))}">'
        f'external &middot; {esc(str(watcher.get("series_class") or "unclassified"))}</span>'
    )


def armed_readout(record: Mapping[str, Any]) -> str:
    triggers = record.get("triggers") or []
    armed = sum(1 for t in triggers if t.get("armed"))
    return (
        f'<span class="alm-armed" title="conditions the corpus can vouch are holding">'
        f"{armed}&#8202;/&#8202;{len(triggers)} armed</span>"
    )


def atlas_link(record: Mapping[str, Any], text: str = "open in the Atlas") -> str:
    view = record.get("atlas_view")
    if not view:
        return ""
    return f'<a class="alm-atlas" href="{esc(view)}">{esc(text)} &rarr;</a>'


def provenance_class(record: Mapping[str, Any]) -> str:
    grounding = grounding_of(record)
    if grounding == "bare_ids":
        return "alm-entry--bare"
    if grounding == "cite_markers":
        return "alm-entry--strict"
    return "alm-entry--sourced"


# --------------------------------------------------------------------------- #
# Rendering — the six sections                                                 #
# --------------------------------------------------------------------------- #


def render_hero(alm: Almanac, census: Mapping[str, Any]) -> str:
    generated = str(alm.meta.get("generated") or "")
    sealed_dates = sorted({str(r["sealed_at"])[:10] for r in alm.records})
    counts = alm.meta.get("counts") or {}
    eph = ephemeris(
        alm,
        above=alm.emergence,
        below=alm.terminations,
        label=(
            f"{len(alm.emergence)} arrival windows above the axis and "
            f"{len(alm.terminations)} ending windows below it, from 2030 to 2526."
        ),
    )
    earliest = min(
        (w for w in (window_of(r)[0] for r in alm.slate) if w), default=BAND_YEARS["near"][0]
    )
    furthest = max(
        (w for w in (window_of(r)[1] for r in alm.slate) if w), default=BAND_YEARS["far"][1]
    )
    return f"""
<section class="alm-hero">
  <div class="container">
    <div class="alm-cart">
      <p class="alm-cart__rule" aria-hidden="true"></p>
      <p class="alm-cart__eyebrow">Prime Radiant &middot; Divergence Ledger &middot; {esc(EDITION)}</p>
      <h1 class="alm-cart__title">The Almanac</h1>
      <p class="alm-cart__year">{esc(EDITION_ROMAN)}</p>
      <p class="alm-cart__stamp">v0 &middot; pre-tournament &middot; unscored</p>
      <p class="alm-cart__rule" aria-hidden="true"></p>
    </div>

    <p class="alm-lede">
      This edition is a tour of what the corpus expects to happen, taken in order of when.
      {len(alm.emergence)} machines that do not exist yet, each with the window it could
      arrive in and the lineage it descends from; {len(alm.terminations)} machines alive
      today, each with the range of years in which it stops being one. The furthest claim
      here lands in {furthest}; the nearest opens in {earliest}. Everything is sealed on an
      append-only chain, so the wording you read is the wording that was committed.
    </p>

    <p class="alm-lede alm-lede--second">
      Read it as a chain of plausibility, not a list of inventions. Every machine in it is
      descended from machines the corpus already holds, and every entry says what would have
      to be observed for it to count as having happened. None of this has been graded &mdash;
      the second edition scores; this one tours. The instrument reading is in the appendix,
      where it belongs while the future is still future.
    </p>

    <figure class="alm-eph__fig">
      <div class="alm-ephwrap">{eph}</div>
      <figcaption>
        <span class="alm-eph__cap">Ephemeris &mdash; the map for the whole tour.</span>
        Every sealed window, 2026&ndash;2526. Arrivals above the axis, endings below it
        &mdash; dashed, because a death window is a claim about a machine that already exists.
        The scale is compressed piecewise and prints its own projection: a year near the reader
        gets {sig(compression_ratio(), 1)}&times; the room a year in the far band does.
        Sealed {esc(sealed_dates[0])}&ndash;{esc(sealed_dates[-1])}; drawn from the Atlas export of {esc(generated)},
        {esc(counts.get("machines", "?"))} cards.
      </figcaption>
    </figure>

    <nav class="alm-toc" aria-label="Contents">
      <p class="alm-toc__title">Contents</p>
      <p class="alm-toc__gloss alm-toc__note">
        The rail at the top of the window carries these six as a scale: each segment is as
        wide as that section&rsquo;s share of the edition, so the necrology looks like the
        two-thirds of the book it is. It stays there while you read, and the lit segment is
        wherever you last jumped.
      </p>
      <ol class="alm-toc__list">
        <li><a href="#calendar"><span class="alm-toc__num">I</span><span class="alm-toc__name">What arrives</span><span class="alm-toc__gloss">{len(alm.emergence)} machines that do not exist yet, in the order they could appear</span></a></li>
        <li><a href="#lineages"><span class="alm-toc__num">II</span><span class="alm-toc__name">The descents</span><span class="alm-toc__gloss">chains walked from a machine you can name to its distant descendant</span></a></li>
        <li><a href="#necrology"><span class="alm-toc__num">III</span><span class="alm-toc__name">What ends</span><span class="alm-toc__gloss">{len(alm.terminations)} living machines and the years in which each stops</span></a></li>
        <li><a href="#record"><span class="alm-toc__num">IV</span><span class="alm-toc__name">The record</span><span class="alm-toc__gloss">the {len(alm.holdouts)} original holdouts, untouched since sealing</span></a></li>
        <li><a href="#appendix"><span class="alm-toc__num">A</span><span class="alm-toc__name">Appendix: the instrument</span><span class="alm-toc__gloss">the year&rsquo;s position, and every condition with its source</span></a></li>
        <li><a href="#colophon"><span class="alm-toc__num">B</span><span class="alm-toc__name">Colophon</span><span class="alm-toc__gloss">hashes, counts, and what this edition does not contain</span></a></li>
      </ol>
    </nav>
  </div>
</section>
"""


def render_position(alm: Almanac, linker: Linker) -> str:
    briefs = top_brief_per_era(alm)
    users = brief_users(alm)
    movers_index = {(m["var"], m["cls"]): m for m in alm.movers}
    slate_movers = slate_prime_movers(alm)
    mover_by_key = {m["id"]: m for m in slate_movers}

    era_rows = []
    for brief in briefs:
        era, var, cls = parse_brief_id(brief["id"])
        table_row = movers_index.get((var, cls)) or {}
        pm = mover_by_key.get(f"pm:{var}:{cls}") or {}
        machines = table_row.get("machines") or []
        limit = pm.get("limit_estimate")
        doubling = pm.get("doubling_estimate")
        facts = [f'{len(machines)} machines']
        if table_row.get("conf") is not None:
            facts.append(f'confidence {sig(float(table_row["conf"]))}')
        if limit is not None:
            facts.append(f"bound {sig(float(limit))}")
        if doubling is not None:
            facts.append(f"doubles in {sig(float(doubling))} yr")
        used = users.get(brief["id"], 0)
        used_text = (
            "no sealed record stands on this brief"
            if used == 0
            else f"{used} sealed record{'s' if used != 1 else ''} stand{'' if used != 1 else 's'} on this brief"
        )
        era_rows.append(
            f'<li class="alm-brief alm-brief--{esc(era.lower())}">'
            f'<p class="alm-brief__era">{esc(era)}<span class="alm-brief__rank">rank {brief["rank"]} of {len(alm.briefs)}</span></p>'
            f'<p class="alm-brief__var">{mover_glyph(cls)}<code>{esc(var)}</code>'
            f'<span class="alm-brief__cls">{esc(cls)}</span></p>'
            f'<p class="alm-brief__facts">{esc(" · ".join(facts))}</p>'
            f'<p class="alm-brief__used">{esc(used_text)}</p>'
            f"</li>"
        )

    mover_rows = []
    for mover in slate_movers:
        var_cls = mover["id"].removeprefix("pm:")
        var, _, cls = var_cls.rpartition(":")
        limit = mover.get("limit_estimate")
        doubling = mover.get("doubling_estimate")
        mover_rows.append(
            "<tr>"
            f'<td class="alm-td--var"><code>{esc(var)}</code></td>'
            f'<td class="alm-td--cls"><span class="alm-cls">{mover_glyph(cls)}{esc(cls)}</span></td>'
            f'<td class="alm-td--num">{len(mover.get("machine_ids") or [])}</td>'
            f'<td class="alm-td--num">{sig(float(doubling)) if doubling is not None else "&mdash;"}</td>'
            f'<td class="alm-td--num">{sig(float(limit)) if limit is not None else "&mdash;"}</td>'
            f'<td class="alm-td--num">{sig(float(mover.get("confidence") or 0))}</td>'
            f'<td class="alm-td--num">{mover["records"]}</td>'
            "</tr>"
        )

    phase_counts = Counter(t.get("phase") for t in alm.tensions)
    total_tensions = sum(phase_counts[p] for p in TENSION_PHASE_ORDER)
    bar_parts = []
    for phase in TENSION_PHASE_ORDER:
        count = phase_counts.get(phase, 0)
        if not count or not total_tensions:
            continue
        pct = count / total_tensions * 100
        bar_parts.append(
            f'<span class="alm-phasebar__seg alm-phasebar__seg--{phase}" '
            f'style="width:{pct:.3f}%" title="{count} {phase}"></span>'
        )
    legend = "".join(
        f'<li class="alm-phaselg alm-phaselg--{phase}"><span class="alm-phaselg__chip"></span>'
        f'{phase}<span class="alm-phaselg__n">{phase_counts.get(phase, 0)}</span></li>'
        for phase in TENSION_PHASE_ORDER
    )

    loading = [t for t in slate_tensions(alm) if t.get("phase") == "loading"]
    loading.sort(key=lambda t: (-t["records"], t["id"]))
    tension_rows = []
    for tension in loading[:8]:
        machines = tension.get("machines") or []
        pair = " ".join(linker.card(m) for m in machines[:2])
        tension_rows.append(
            f'<li class="alm-tension">'
            f'<p class="alm-tension__claim">{esc(tension.get("claim") or "")}</p>'
            f'<p class="alm-tension__meta"><span class="alm-kind">{esc(tension.get("kind") or "")}</span>'
            f"{pair}"
            f'<span class="alm-tension__n">{tension["records"]} sealed records stand on it</span></p>'
            f'<p class="alm-tension__signal"><span class="alm-key">ruptures when</span>'
            f'{esc(tension.get("rupture_signal") or "—")}</p>'
            f"</li>"
        )

    integrable_total = sum(1 for m in alm.movers if m.get("integrable"))
    quote = quote_block(pull_quote(alm, "position"), linker)

    return f"""
<div class="alm-appx__part" id="position">
    <h3 class="alm-h2 alm-h2--appx">The year&rsquo;s position</h3>
    <p class="alm-appx__gloss">
      Where the corpus says the present sits. The quantities the whole tour stands on, a
      contradiction census, and the eight loading tensions the slate leans on hardest.
    </p>

    <p class="alm-prose">
      The trunk does not hold opinions about the future; it holds
      <em>quantities</em>. A prime mover is a measured trend across a set of cards, and an
      <em>integrable</em> one is a quantity that accumulates — it must eventually discharge
      or saturate, and cannot simply continue. The corpus carries {integrable_total} integrable
      movers among {len(alm.movers)}. The whole future slate stands on {len(slate_movers)} of them.
    </p>

    <h3 class="alm-h3" id="position-briefs">The top-ranked brief in each era</h3>
    <p class="alm-note">
      Briefs are the WS1 ledger&rsquo;s ranked questions — one integrable mover, the machines
      carrying it, and the tensions it is paired with. {len(alm.briefs)} exist, twelve per era,
      ranked against each other rather than within their era. These are the highest-ranked in
      Modernity, Divergence and Liveness; the gap between their ranks is itself a reading of
      where the corpus thinks the pressure is.
    </p>
    <ol class="alm-briefs">{"".join(era_rows)}</ol>

    <h3 class="alm-h3" id="position-movers">The quantities that accumulate toward discharge</h3>
    <p class="alm-note">
      Every mover here is integrable. <em>Doubles in</em> is the fitted doubling time in years,
      where one was fitted; <em>bound</em> is the declared ceiling the quantity is running at.
      <em>Records</em> counts how many sealed prophecies cite the mover as material.
    </p>
    <div class="alm-tablewrap">
      <table class="alm-table">
        <thead><tr>
          <th scope="col">prime mover</th><th scope="col">trajectory</th>
          <th scope="col" class="alm-td--num">machines</th>
          <th scope="col" class="alm-td--num">doubles in</th>
          <th scope="col" class="alm-td--num">bound</th>
          <th scope="col" class="alm-td--num">conf.</th>
          <th scope="col" class="alm-td--num">records</th>
        </tr></thead>
        <tbody>{"".join(mover_rows)}</tbody>
      </table>
    </div>
    <ul class="alm-traj">{"".join(
        f'<li class="alm-traj__item">{mover_glyph(cls)}'
        f'<span class="alm-traj__name">{esc(cls)}</span>'
        f'<span class="alm-traj__gloss">{esc(gloss)}</span></li>'
        for cls, gloss in sorted(MOVER_CLASS_GLOSS.items())
    )}</ul>

    {quote}

    <h3 class="alm-h3">The contradiction census</h3>
    <p class="alm-note">
      {total_tensions} tensions are recorded across the corpus. A tension that is
      <em>loading</em> has not discharged; the ledger names the signal that would mean it had.
    </p>
    <div class="alm-phasebar" role="img" aria-label="{esc(", ".join(f"{phase_counts.get(p, 0)} {p}" for p in TENSION_PHASE_ORDER))}">{"".join(bar_parts)}</div>
    <ul class="alm-phaselgs">{legend}</ul>

    <h3 class="alm-h3" id="position-tensions">The eight the slate leans on hardest</h3>
    <ol class="alm-tensions">{"".join(tension_rows)}</ol>
</div>
"""


def render_appendix(
    alm: Almanac, linker: Linker, census: Mapping[str, Any], refs: Crossrefs
) -> str:
    """The instrument reading, demoted to the back of the book.

    The first edition led on ``0 of 216 conditions armed``. That number is
    correct and it is not a finding: every window in this book opens in the
    future, so nothing has had the opportunity to come true. Leading on it told
    a reader the edition had failed at something it was not attempting. It
    belongs here, in context, next to the machinery that produced it.
    """
    slate = sorted(alm.slate, key=order_key)
    threshold = alm.records[0].get("publish_threshold", 0.8)

    notice_record = slate[0]
    notice = str(
        (notice_record["sidecar"].get("publication") or {}).get("notice") or ""
    ).strip()
    # The ledger's notice repeats its own banner as line 1; the section already
    # carries that as a heading, so it is dropped rather than printed twice.
    notice_lines = [
        stripped
        for line in notice.splitlines()
        if (stripped := line.strip("─ ").strip())
        and stripped.lower() != "watchlist, not a prediction"
    ]
    notice_html = "".join(f"<p>{esc(line)}</p>" for line in notice_lines)

    mover_groups = census["by_mover"]
    mover_rows = []
    for voucher in sorted(mover_groups, key=lambda k: (-len(mover_groups[k]), k)):
        triggers = mover_groups[voucher]
        var_cls = voucher.split("pm:", 1)[-1]
        var, _, cls = var_cls.rpartition(":")
        thresholds = sorted({str(t.get("threshold") or "").strip() for t in triggers} - {""})
        # Each watcher is a record on this same slate, so it is printed as a
        # link back to its entry rather than as a name the reader has to go
        # hunting for. Deduped on entry id, ordered by the name shown.
        watchers = sorted(
            {(str(t["label"] or t["entry_id"]), str(t["entry_id"])) for t in triggers}
        )
        watcher_links = "".join(
            xref(refs.numeral(entry_id), entry_id, name, title="the record this condition belongs to")
            if refs.known(entry_id)
            else f'<span class="alm-xref alm-xref--flat">{esc(name)}</span>'
            for name, entry_id in watchers
        )
        mover_rows.append(
            f'<li class="alm-watch">'
            f'<p class="alm-watch__var">{trigger_box(False)}<code>{esc(var)}</code>'
            f'<span class="alm-watch__cls">{mover_glyph(cls)}{esc(cls)}</span>'
            f'<span class="alm-watch__n">{len(triggers)} '
            f'condition{"s" if len(triggers) != 1 else ""}</span></p>'
            f'<p class="alm-watch__thresh"><span class="alm-key">thresholds</span>'
            f'{linker.prose(" · ".join(thresholds)) if thresholds else "—"}</p>'
            f'<p class="alm-watch__who"><span class="alm-key">watched by</span>'
            f"{watcher_links}</p>"
            f"</li>"
        )

    tension_groups = census["by_tension"]
    mover_conditions = sum(len(v) for v in mover_groups.values())
    tension_conditions = sum(len(v) for v in tension_groups.values())
    tension_cards = sorted(
        {v.split("tn:", 1)[-1].rsplit(":", 1)[0] for v in tension_groups}
    )
    tension_card_links = " ".join(linker.card(c) for c in tension_cards[:14])

    attr = attribution_census(alm)
    bound_rows = "".join(
        f'<li class="alm-bind"><span class="alm-bind__n">{count}</span>'
        f'<span class="alm-bind__kind">{esc(BINDING_GLOSS.get(kind, kind))}</span></li>'
        for kind, count in attr["by_kind"].items()
    )
    watcher_rows = "".join(
        f'<li class="alm-watchcls"><span class="alm-watchcls__n">{count}</span>'
        f'<span class="alm-watchcls__name">{esc(name)}</span>'
        f'<span class="alm-watchcls__eg">{esc(", ".join(examples[:2]))}</span></li>'
        for name, count, examples in attr["watchers"]
    )

    nearest = slate[:6]
    near_blocks = []
    for record in nearest:
        kind_word = "emergence" if record["kind"] == "emergence" else "termination"
        subject = record.get("label") or short_id(record.get("target_card_id") or "")
        near_blocks.append(
            f'<article class="alm-entry {provenance_class(record)}">'
            f'<p class="alm-entry__when">{esc(window_label(record))}</p>'
            f'<div class="alm-entry__body">'
            f'<h4 class="alm-entry__label">{esc(subject)}'
            f'<span class="alm-chip alm-chip--{esc(kind_word)}">{esc(kind_word)}</span></h4>'
            f'<p class="alm-entry__claim">{esc(record.get("claim") or record.get("text") or "")}</p>'
            f'<p class="alm-entry__key"><span class="alm-key">what would have to become true</span>{armed_readout(record)}</p>'
            f"{trigger_rows(record, linker, alm)}"
            f'<p class="alm-entry__disc"><span class="alm-key">discriminator</span>'
            f'{esc(record.get("discriminator") or "—")}</p>'
            # This block is the record's second printing. Its canonical anchor
            # belongs to the first, so what it carries is a way back to it.
            f'<p class="alm-entry__xrefs"><span class="alm-key">printed in full at</span>'
            f'{xref(refs.numeral(str(record["entry_id"])), str(record["entry_id"]), "its entry")}</p>'
            f"</div></article>"
        )

    grounding_rows = "".join(
        f'<li class="alm-groundnote">'
        + (
            xref(refs.numeral(str(row["entry_id"])), str(row["entry_id"]), str(row["entry_id"]))
            if refs.known(str(row["entry_id"]))
            else f'<code>{esc(row["entry_id"])}</code>'
        )
        + f'<span class="alm-groundnote__why">{esc(row["binding"]["why"])}</span>'
        f'<span class="alm-groundnote__cards">'
        + " ".join(linker.card(c["id"]) for c in row["binding"]["detail"]["resolved_cards"])
        + "</span></li>"
        for row in sorted(
            (r for r in alm.attributions.values() if r.get("row_type") == "grounding"),
            key=lambda r: str(r["entry_id"]),
        )
    )
    grounding_block = (
        f'<h3 class="alm-h3" id="watch-bare">The records whose citations came back bare</h3>'
        f'<p class="alm-note">Their date rules are drawn dashed throughout, which reads as '
        f'thin grounding. It is not: the ids are there and they resolve. What the verifier '
        f'objected to was the punctuation.</p>'
        f'<ul class="alm-groundnotes">{grounding_rows}</ul>'
        if grounding_rows
        else ""
    )

    parts: list[tuple[str, str]] = [
        ("position", "The year&rsquo;s position"),
        ("position-briefs", "Top brief per era"),
        ("position-movers", "Quantities that accumulate"),
        ("position-tensions", "The eight leaned on hardest"),
        ("watchlist", "The watchlist, with sources"),
        ("watch-movers", "Conditions by prime mover"),
        ("watch-unsourced", "The conditions left unsourced"),
        ("watch-external", "The genuinely external"),
        *(( ("watch-bare", "Citations that came back bare"),) if grounding_rows else ()),
        ("watch-nearest", "The six nearest windows"),
    ]
    part_jumps = [
        (anchor, f'<span class="alm-jump__name">{name}</span>') for anchor, name in parts
    ]

    return f"""
<section class="alm-sec alm-sec--appx" id="appendix">
  <div class="container">
    {section_head("A", "Appendix: the instrument", "Everything above is a claim about the future. This is the machine that made it, and the honest reading of how much of it the corpus can currently check.", anchor="appendix")}

    {jump_bar(part_jumps, key="in this appendix", label="Parts of the appendix", cls="alm-jump--parts")}

    <p class="alm-status">
      <strong>Instrument status.</strong> {census["armed"]} of {census["total"]} trigger
      conditions across the slate are armed — that is, corpus-backed as holding today. That
      number is expected to be {census["armed"]} in this edition: every window here opens in
      the future, so nothing has had the chance to come true yet. Armed fractions matter at
      review time. The second edition grades; this one tours.
    </p>

    <p class="alm-prose">
      The vault rule ({VAULT_THRESHOLD_NOTE}) publishes a conditional prophecy only when
      {sig(float(threshold))} of its trigger conditions are corpus-backed as holding. Under a
      conditional shape all {len(slate)} slate records would be vaulted — the ledger would have
      recorded the project&rsquo;s central output and then refused to show it. They seal as
      <em>dated</em> instead, so the window is the claim and the trigger set is its support,
      and the gap between the two is printed rather than hidden.
    </p>

    <blockquote class="alm-notice">
      <p class="alm-notice__title">Watchlist, not a prediction</p>
      {notice_html}
      <cite>the notice the ledger attached to <code>{esc(notice_record["entry_id"])}</code>, and to every other record on this slate</cite>
    </blockquote>

    {render_position(alm, linker)}

    <div class="alm-appx__part" id="watchlist">
      <h3 class="alm-h2 alm-h2--appx">The watchlist, with sources</h3>
      <p class="alm-appx__gloss">
        Every trigger condition on the slate, and what would have to be watched to see it.
      </p>

      <p class="alm-prose">
        {census["vouched"]} of {census["total"]} conditions were vouched at seal time — written
        directly against something the trunk measures. {mover_conditions} of those wait on a
        prime mover, and only {len(mover_groups)} distinct movers stand behind them: the short
        list of quantities that, if they moved, would light the most of this book at once.
      </p>
      <ol class="alm-watches" id="watch-movers">{"".join(mover_rows)}</ol>

      <p class="alm-note alm-note--after">
        Another {tension_conditions} vouched conditions wait on {len(tension_groups)} named
        tensions inside specific machines — chiefly {tension_card_links} — each with a rupture
        signal recorded on its card.
      </p>

      <h3 class="alm-h3" id="watch-unsourced">The {attr["total"]} conditions the seal left unsourced</h3>
      <p class="alm-prose">
        The first edition printed these as prose observables with no source and no binding,
        under a line that amounted to a shrug: <em>no series in this corpus can see them</em>.
        Sealed records cannot be edited — the chain covers their content — so the fix is an
        append-only addendum beside the registry, which names the record each condition came
        from and then either binds it to a corpus quantity or names the class of real-world
        series that could watch it. <strong>{attr["bound"]} of {attr["total"]}</strong> turned
        out to be bindable. The shrug was mostly a matching failure, not a blind spot.
      </p>
      <ol class="alm-binds">{bound_rows}</ol>

      <h3 class="alm-h3" id="watch-external">The {attr["external"]} that really are external</h3>
      <p class="alm-note">
        These need a series the corpus does not have. Naming the series is the point: it turns
        the gap into a shopping list for whoever widens the instrument next.
      </p>
      <ol class="alm-watchcls-list">{watcher_rows}</ol>

      {grounding_block}

      <h3 class="alm-h3" id="watch-nearest">The six nearest windows, condition by condition</h3>
      <p class="alm-note">
        Sorted by the year each window opens. Each box is a condition; a filled box would mean
        the corpus vouches it is holding today. Each carries its source or its named watcher.
      </p>
      <div class="alm-entries">{"".join(near_blocks)}</div>
      <p class="alm-note alm-note--after">
        The other {len(slate) - len(nearest)} records carry their own trigger sets; the full
        addendum is <code>{esc(ATTRIBUTIONS.as_posix())}</code>, hashed in the colophon.
      </p>
    </div>
  </div>
</section>
"""


def render_calendar(alm: Almanac, linker: Linker, refs: Crossrefs) -> str:
    _, _, index = lineage_forest(alm)
    quote = quote_block(pull_quote(alm, "calendar"), linker, verse=True)
    bare = [r for r in alm.slate if grounding_of(r) == "bare_ids"]

    band_blocks = []
    band_jumps: list[tuple[str, str]] = []
    for band in ("near", "mid", "far"):
        records = sorted(
            [r for r in alm.emergence if band_of(r) == band], key=order_key
        )
        if not records:
            continue
        y0, y1 = BAND_YEARS[band]
        ribbon = ephemeris(
            alm,
            above=records,
            below=[],
            lit=True,
            axis=False,
            label=f"{len(records)} {band}-band windows on the edition's time axis",
        )
        # Chronological, not grouped by domain: this section is a walk through
        # the future in the order it could happen, and a reader following a
        # tour should not be sent back to 2030 five times to pick up a new
        # subject heading. Domain rides along on each entry as a chip instead.
        entries = "".join(
            render_emergence_entry(record, linker, index, refs) for record in records
        )
        domains = Counter(str(r.get("domain") or "unfiled") for r in records)
        domain_line = " &middot; ".join(
            f"{count} {esc(name)}" for name, count in sorted(domains.items())
        )
        band_jumps.append(
            (
                f"band-{band}",
                f'<span class="alm-jump__years">{y0}&ndash;{y1}</span>'
                f'<span class="alm-jump__name">{esc(BAND_TITLE[band])}</span>'
                f'<span class="alm-jump__n">{len(records)}</span>',
            )
        )

        band_blocks.append(
            f'<section class="alm-band alm-band--{band}" id="band-{band}">'
            f'<header class="alm-band__head">'
            f'<p class="alm-band__years">{y0}&ndash;{y1}</p>'
            f'<h3 class="alm-band__title">{esc(BAND_TITLE[band])}'
            f'<span class="alm-band__reg">{esc(BAND_REGISTER[band])} register</span>'
            f'<span class="alm-band__n">{len(records)} machines</span></h3>'
            f'<p class="alm-band__gloss">{BAND_GLOSS[band]}</p>'
            f'<p class="alm-band__domains">{domain_line}</p>'
            f'<figure class="alm-ribbon"><div class="alm-ephwrap">{ribbon}</div>'
            f"<figcaption>Where this band's {len(records)} windows fall on the "
            f"tour's map.</figcaption></figure>"
            f"</header>"
            f'<div class="alm-entries">{entries}</div>'
            f"</section>"
        )

    return f"""
<section class="alm-sec" id="calendar">
  <div class="container">
    {section_head("I", "What arrives", f"{len(alm.emergence)} machines that do not exist yet, taken in the order they could appear. Each carries the window it opens in, what it descends from, and the thing you would have to observe for it to count as having happened.", anchor="calendar")}

    {jump_bar(band_jumps, key="three bands", label="Bands of this section", cls="alm-jump--bands")}

    {quote}

    <p class="alm-prose">
      These are not inventions. Every machine below is descended from machines the corpus
      already holds, and the descent is recorded rather than asserted: an entry says
      <span class="alm-key">born from</span> and then names its parents. A
      <span class="alm-parent alm-parent--card"><span class="alm-cardref">solid parent</span></span>
      is a real card you can open. A <span class="alm-parent alm-parent--candidate">dashed
      parent</span> is another machine on this same tour — something that has to arrive
      first. Three bands, each further out and each correspondingly less willing to describe
      furniture.
    </p>
    <p class="alm-note">
      Line style carries provenance throughout, here and in the necrology. The rule beside an
      entry&rsquo;s date is solid where the knowledge graph vouched for strict
      <code>[cite_machine:…]</code> markers, and dashed on the {len(bare)} records that cited
      bare resolvable ids instead — the same verification minus the punctuation, printed as the
      weaker grade rather than laundered into the stronger one. What those {len(bare)} records
      actually resolve to is in <a href="#appendix">the appendix</a>.
    </p>

    {"".join(band_blocks)}
  </div>
</section>
"""


def render_lineages(alm: Almanac, linker: Linker, refs: Crossrefs) -> str:
    roots, children, index = lineage_forest(alm)
    deep = sum(1 for entry in index if any(entry in kids for kids in children.values()))
    walks = "".join(
        render_descent(root, children, index, alm, linker, refs) for root in roots
    )
    steps = Counter(root for entries in refs.chains.values() for root in entries)
    chain_jumps = [
        (
            descent_anchor(root),
            f'<span class="alm-jump__years">{esc(window_label(index[root]))}</span>'
            f'<span class="alm-jump__name">{esc(index[root].get("label") or short_id(root))}</span>'
            f'<span class="alm-jump__n">{steps[root]}</span>',
        )
        for root in roots
    ]

    return f"""
<section class="alm-sec" id="lineages">
  <div class="container">
    {section_head("II", "The descents", f"{deep} of these machines stand on another machine that does not exist yet. Walked from the bottom — from something with a founding date — each chain reads as one continuous inheritance.", anchor="lineages")}

    {jump_bar(chain_jumps, key=f"{len(roots)} chains", label="Formation chains", cls="alm-jump--chains")}

    <p class="alm-prose">
      A formation chain is the tour's real argument. Read downward: each step is a machine
      that could only exist because the one above it did. The chains run three hypothetical
      machines deep, which means the last step in some of these walks is four centuries and
      three unbuilt machines away from a card with a real founding date — and every link is
      recorded in the ledger rather than left in the prose. This is a forest, not a tree: a
      machine may descend from two parents, and then it appears under both.
    </p>
    <p class="alm-note">
      Every name in a walk is a link back to that machine&rsquo;s full entry in
      <a href="#calendar">§&#8202;I</a>, and every card a walk begins from carries its own
      ending in <a href="#necrology">§&#8202;III</a> where the necrology condemns it.
    </p>

    <div class="alm-forest">{walks}</div>
  </div>
</section>
"""


def render_emergence_entry(
    record: Mapping[str, Any], linker: Linker, index: Mapping[str, Any], refs: Crossrefs
) -> str:
    pronouncement = str(record.get("text") or "")
    domain = str(record.get("domain") or "unfiled")
    return (
        f'<article class="alm-entry {provenance_class(record)}" id="{esc(record["entry_id"])}">'
        f'<p class="alm-entry__when">{esc(window_label(record))}</p>'
        f'<div class="alm-entry__body">'
        f'<h5 class="alm-entry__label">{esc(record.get("label") or "")}'
        f'<span class="alm-chip alm-chip--domain" title="{esc(DOMAIN_GLOSS.get(domain, ""))}">'
        f"{esc(domain)}</span></h5>"
        f'<p class="alm-entry__claim">{esc(record.get("claim") or "")}</p>'
        f'<div class="alm-entry__pron"><p>{linker.prose(pronouncement)}</p></div>'
        f"{formed_on_list(record, linker, index, refs)}"
        f'<p class="alm-entry__disc"><span class="alm-key">how we&rsquo;d know</span>'
        f'{esc(record.get("discriminator") or "—")}</p>'
        f'{appears_in(str(record["entry_id"]), refs)}'
        f'<p class="alm-entry__foot">'
        f'<span class="alm-entry__prob">confidence {sig(float(record.get("probability") or 0))}</span>'
        f'<span class="alm-entry__rev">first reviewed {esc(str(record.get("review_date") or ""))}</span>'
        f'<code class="alm-entry__id">{esc(record["entry_id"])}</code>'
        f"{atlas_link(record, 'see it on the Atlas')}</p>"
        f"</div></article>"
    )


#: The connective that introduces each step of a descent. Indexed by depth, so
#: a walk reads as one sentence carried down the chain rather than as a tree
#: diagram with the prose left to the reader.
DESCENT_LEAD = (
    "which makes possible",
    "and on that stands",
    "and finally, resting on all of it",
)


def render_descent(
    entry_id: str,
    children: Mapping[str, list[str]],
    index: Mapping[str, Any],
    alm: Almanac,
    linker: Linker,
    refs: Crossrefs,
    *,
    depth: int = 0,
) -> str:
    """One formation chain, walked downward as a narrative rather than a tree.

    At ``depth=0`` the walk opens on the real cards the chain starts from —
    machines with founding dates, which is what makes the rest of it legible as
    inheritance rather than as invention. Every deeper step is introduced by a
    connective so the chain reads continuously.
    """
    record = index.get(entry_id)
    if record is None:
        return ""
    kids = children.get(entry_id, [])
    inner = "".join(
        render_descent(kid, children, index, alm, linker, refs, depth=depth + 1)
        for kid in kids
    )
    kids_html = f'<div class="alm-desc__kids">{inner}</div>' if inner else ""

    step = (
        f'<div class="alm-desc alm-desc--d{depth}">'
        f'<p class="alm-desc__lead">{esc(DESCENT_LEAD[min(depth, len(DESCENT_LEAD) - 1)])}</p>'
        if depth
        else f'<div class="alm-desc alm-desc--d0" id="{esc(descent_anchor(entry_id))}">'
    )
    body = (
        f'<p class="alm-desc__row">'
        f'<span class="alm-desc__when">{esc(window_label(record))}</span>'
        f'<a class="alm-desc__name" href="#{esc(entry_id)}">{esc(record.get("label") or "")}</a>'
        f'<span class="alm-desc__band">{esc(band_of(record))}</span>'
        f'<span class="alm-desc__sec">{xref("I", entry_id, "full entry")}</span></p>'
        f'<p class="alm-desc__claim">{esc(record.get("claim") or "")}</p>'
    )

    if depth == 0:
        cards = [
            ref
            for ref in (record.get("formed_on") or [])
            if not ref.startswith("candidate:")
        ]
        opener = (
            '<p class="alm-desc__from"><span class="alm-key">it begins with</span>'
            + " ".join(
                f'<span class="alm-desc__card">{linker.card(c)}{ends_at_link(c, refs)}</span>'
                for c in cards[:4]
            )
            + ("&hellip;" if len(cards) > 4 else "")
            + "</p>"
            if cards
            else ""
        )
        return f"{step}{opener}{body}{kids_html}</div>"
    return f"{step}{body}{kids_html}</div>"


def render_necrology(alm: Almanac, linker: Linker, refs: Crossrefs) -> str:
    records = sorted(alm.terminations, key=order_key)
    quote = quote_block(pull_quote(alm, "necrology"), linker)
    series = {s["machine"]: s for s in alm.salience}
    manifest = alm.salience_manifest

    modes = Counter(str(r.get("mode") or "") for r in records)
    legend = "".join(
        f'<li class="alm-mode"><span class="alm-mode__glyph">{mode_glyph(mode)}</span>'
        f'<span class="alm-mode__name">{esc(mode)}</span>'
        f'<span class="alm-mode__n">{modes.get(mode, 0)}</span>'
        f'<span class="alm-mode__gloss">{esc(MODE_GLOSS[mode])}</span></li>'
        for mode in ("succession", "zombie", "sublimation", "rupture")
    )

    ribbon = ephemeris(
        alm,
        above=[],
        below=records,
        lit=True,
        axis=False,
        label=f"{len(records)} termination windows on the edition's time axis",
    )

    # The census index. At 20 records a reader scrolls; at 200-plus they arrive
    # wanting one machine, so the section opens with an alphabetical lookup of
    # every condemned machine and its range, each row jumping to the full entry.
    # The lookup is grouped by initial and preceded by a jump bar carrying only
    # the letters that have an entry, because a bar with dead letters in it is a
    # bar that lies about the census.
    groups = census_groups(alm, linker)
    az_links = [(letter_anchor(letter), esc(letter)) for letter, _ in groups]
    letter_blocks = []
    for letter, group in groups:
        rows = []
        for record in group:
            target = str(record.get("target_card_id") or "")
            opens, closes = window_of(record)
            rows.append(
                f'<li class="alm-census"><a class="alm-census__name" '
                f'href="#{esc(record["entry_id"])}">{esc(linker.name(target))}</a>'
                f'<span class="alm-census__range">{opens}&ndash;{closes or "—"}</span>'
                f'<span class="alm-census__mode">{mode_glyph(str(record.get("mode") or ""))}'
                f'{esc(str(record.get("mode") or ""))}</span></li>'
            )
        letter_blocks.append(
            f'<div class="alm-censusgrp" id="{esc(letter_anchor(letter))}">'
            f'<h4 class="alm-censusgrp__l">{esc(letter)}'
            f'<span class="alm-censusgrp__n">{len(group)}</span>'
            f'<a class="alm-censusgrp__back" href="#census">A&ndash;Z</a></h4>'
            f'<ol class="alm-censuslist">{"".join(rows)}</ol></div>'
        )

    decades: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        opens, _ = window_of(record)
        decades[((opens or 0) // 10) * 10].append(record)

    blocks = []
    decade_jumps: list[tuple[str, str]] = []
    for decade in sorted(decades):
        entries = []
        for record in decades[decade]:
            target = str(record.get("target_card_id") or "")
            arc = series.get(target)
            spark = (
                f'<span class="alm-entry__spark" title="Wikipedia attention, 2015–2026">'
                f'{sparkline(arc["points"])}<span class="alm-entry__sparklabel">attention to 2026</span></span>'
                if arc
                else ""
            )
            mode = str(record.get("mode") or "")
            successor = str(record.get("successor_hint") or "")
            # A successor named as a resolvable id, where that machine is itself
            # sealed on this slate, is a sentence the reader can walk: the thing
            # that takes over has its own record, and its own ending.
            successor_xrefs = "".join(
                ends_at_link(match.group(1), refs)
                for match in _BARE_ID_RE.finditer(successor)
                if match.group(1) in refs.ends_at
                and refs.ends_at[match.group(1)] != str(record["entry_id"])
            )
            heirs = substrate_links(target, refs)
            blocks_line = (
                f'<article class="alm-entry {provenance_class(record)}" id="{esc(record["entry_id"])}">'
                f'<p class="alm-entry__when">{esc(window_label(record))}</p>'
                f'<div class="alm-entry__body">'
                f'<h5 class="alm-entry__label">{esc(record.get("label") or "")}'
                f'<span class="alm-chip alm-chip--mode">{mode_glyph(mode)}{esc(mode)}</span></h5>'
                f'<p class="alm-entry__target"><span class="alm-key">the machine</span>'
                f"{linker.card(target, label=linker.name(target))}{spark}</p>"
                f'<p class="alm-entry__claim">{esc(record.get("claim") or "")}</p>'
                f'<div class="alm-entry__pron"><p>{linker.prose(str(record.get("text") or ""))}</p></div>'
                f'<p class="alm-entry__succ"><span class="alm-key">what takes over</span>'
                f"{linker.bare(_CITE_RE.sub(r'\\1', successor)) if successor else '—'}"
                f"{successor_xrefs}</p>"
                f'<p class="alm-entry__disc"><span class="alm-key">how we&rsquo;d know</span>'
                f'{esc(record.get("discriminator") or "—")}</p>'
                + (
                    '<p class="alm-entry__heirs"><span class="alm-key">substrate for</span>'
                    + "".join(heirs)
                    + (
                        f'<span class="alm-entry__more">and '
                        f"{len(refs.substrate_for.get(target, [])) - len(heirs)} more</span>"
                        if len(refs.substrate_for.get(target, [])) > len(heirs)
                        else ""
                    )
                    + "</p>"
                    if heirs
                    else ""
                )
                + f'{appears_in(str(record["entry_id"]), refs)}'
                f'<p class="alm-entry__foot">'
                f'<span class="alm-entry__prob">confidence {sig(float(record.get("probability") or 0))}</span>'
                f'<span class="alm-entry__rev">first reviewed {esc(str(record.get("review_date") or ""))}</span>'
                f'<code class="alm-entry__id">{esc(record["entry_id"])}</code>'
                f"{atlas_link(record, 'see it on the Atlas')}</p>"
                f"</div></article>"
            )
            entries.append(blocks_line)
        anchor = f"decade-{decade}"
        decade_jumps.append(
            (
                anchor,
                f'<span class="alm-jump__years">{decade}s</span>'
                f'<span class="alm-jump__n">{len(decades[decade])}</span>',
            )
        )
        blocks.append(
            f'<div class="alm-decade" id="{esc(anchor)}">'
            f'<h4 class="alm-decade__title">windows opening in the {decade}s'
            f'<span class="alm-decade__n">{len(decades[decade])}</span></h4>'
            f'<div class="alm-entries">{"".join(entries)}</div></div>'
        )

    covered = sum(1 for r in records if str(r.get("target_card_id") or "") in series)
    coverage = manifest.get("coverage_of_corpus")
    coverage_text = (
        f"{float(coverage) * 100:.1f}% of the corpus"
        if isinstance(coverage, (int, float))
        else "a small fraction of the corpus"
    )

    top_mode, top_count = modes.most_common(1)[0] if modes else ("", 0)
    share = (top_count / len(records)) if records else 0.0
    return f"""
<section class="alm-sec" id="necrology">
  <div class="container">
    {section_head("III", "What ends", f"Every machine the corpus says is alive today — {len(records)} of them — with the range of years in which it stops being one, how it goes, and what takes over.", anchor="necrology")}

    {quote}

    <p class="alm-prose">
      This is a census, not a selection. Every living machine in the corpus carries an expected
      death range here, because a machine the model has no opinion about is a gap in the model.
      The ranges are wide where they should be: something that has already outlasted several
      centuries gets a window measured in centuries, and that is a finding rather than a hedge.
      What is never allowed is a machine with no range at all.
    </p>
    <p class="alm-prose">
      Machines rarely die cleanly, so each record names a <em>mode</em> rather than a date of
      death. The four are drawn as line-work: what happens to the line is what happens to the
      machine.
    </p>
    <ul class="alm-modes">{legend}</ul>
    <p class="alm-note">
      The distribution is reported, not tuned. {top_count} of {len(records)} records read the
      ending as <em>{esc(top_mode)}</em> ({share * 100:.0f}%). Getting to a number worth
      printing took two corrections. The first slate ran succession-heavy because the question
      asked for the mode and &ldquo;what takes over the function&rdquo; in one breath, which
      presupposes an heir. The fix for that warned against succession and rupture while
      describing the other two approvingly &mdash; and promptly produced a run with no
      successions and no ruptures at all, which is the same error facing the other way. The
      question now names one characteristic reflex per mode, so every option carries the same
      warning, and rotates their order per machine so list position is not a hidden prior.
      Records sealed before each correction keep their original wording: the chain is
      append-only, and a distribution that has been quietly re-rolled is not evidence.
    </p>

    <figure class="alm-ribbon alm-ribbon--wide"><div class="alm-ephwrap">{ribbon}</div>
      <figcaption>Every death window on the tour's axis, dashed. At this density the drawing is
      a texture: where it thickens is where the corpus expects a great many machines to end at
      once. Earliest opens {esc(str(window_of(records[0])[0]))}.</figcaption>
    </figure>

    <div class="alm-censusbox" id="census">
      <p class="alm-censusbox__sum">Find a machine &mdash; all {len(records)}, alphabetically, with their ranges. Each name jumps to its full entry below.</p>
      {jump_bar(az_links, key="A–Z", label="Census, by initial", cls="alm-jump--az")}
      <div class="alm-censusgrps">{"".join(letter_blocks)}</div>
    </div>

    {jump_bar(decade_jumps, key="entries by decade", label="Decades in which windows open", cls="alm-jump--decades")}

    {"".join(blocks)}

    <p class="alm-note alm-note--after">
      {covered} of the {len(records)} condemned machines have a measured attention arc in this
      edition; the Salience Observatory covers {esc(coverage_text)}, because Wikipedia
      pageviews begin in 2015 and a century-scale source is still an open licensing question.
      The other {len(records) - covered} are sentenced without a chart.
    </p>
  </div>
</section>
"""


def render_record(alm: Almanac, linker: Linker) -> str:
    holdouts = sorted(alm.holdouts, key=lambda r: r["seq"])
    blocks = []
    for record in holdouts:
        bands = record.get("tolerance_bands") or []
        band_rows = "".join(
            f'<li><code>{esc(b.get("metric", ""))}</code> '
            f'<span class="alm-hold__rel">{esc(b.get("relation", ""))}</span> '
            f'<span class="alm-hold__val">{esc(b.get("value", ""))}</span>'
            + (f' <span class="alm-hold__unit">{esc(b["unit"])}</span>' if b.get("unit") else "")
            + (f' <span class="alm-hold__note">{esc(b["note"])}</span>' if b.get("note") else "")
            + "</li>"
            for b in bands
        )
        source = record.get("source") or {}
        lines = source.get("lines") or []
        line_ref = f"§{lines[0]}&ndash;{lines[1]}" if len(lines) == 2 else ""
        criteria = "".join(
            f"<li>{esc(c)}</li>" for c in (record.get("resolution_criteria") or [])
        )
        blocks.append(
            f'<article class="alm-entry alm-entry--holdout" id="{esc(record["entry_id"])}">'
            f'<p class="alm-entry__when">{esc(str(record.get("review_date") or ""))}</p>'
            f'<div class="alm-entry__body">'
            f'<h5 class="alm-entry__label">P{record["seq"]}'
            f'<span class="alm-chip alm-chip--sealed">sealed {esc(str(record["sealed_at"])[:10])}</span></h5>'
            f'<p class="alm-entry__claim">{esc(record.get("text") or "")}</p>'
            f'<p class="alm-entry__key"><span class="alm-key">stated probability</span>'
            f'<span class="alm-prob">{sig(float(record.get("probability") or 0))}</span></p>'
            f'<p class="alm-key">resolves if</p><ol class="alm-hold__crit">{criteria}</ol>'
            f'<p class="alm-key">tolerance bands</p><ul class="alm-hold__bands">{band_rows}</ul>'
            f'<p class="alm-entry__foot">'
            f'<span class="alm-entry__src">{esc(source.get("file", ""))} {line_ref}</span>'
            f'<code class="alm-entry__id">{esc(record["entry_id"])}</code></p>'
            f"</div></article>"
        )

    first = holdouts[0]
    holdout_jumps = [
        (
            str(record["entry_id"]),
            f'<span class="alm-jump__years">P{record["seq"]}</span>'
            f'<span class="alm-jump__name">due {esc(str(record.get("review_date") or ""))}</span>',
        )
        for record in holdouts
    ]
    return f"""
<section class="alm-sec" id="record">
  <div class="container">
    {section_head("IV", "The record", f"The {len(holdouts)} original holdout predictions, at seq 1–{holdouts[-1]["seq"]} of the chain, byte-for-byte as sealed on {str(first["sealed_at"])[:10]}.", anchor="record")}

    {jump_bar(holdout_jumps, key=f"{len(holdouts)} holdouts", label="Holdout predictions", cls="alm-jump--holdouts")}

    <p class="alm-prose">
      These came first and they are the only records on the ledger that were not written by a
      head. They were transcribed verbatim out of the Wave&nbsp;7 cross-era validation
      scorecard, with their thresholds restated and nothing inferred — which is why they carry
      a source file, a line range and a digest instead of a trace id. They are dated
      predictions, so the vault rule does not apply to them and their armed fraction is null
      rather than zero. Nothing in this edition touches them. The first comes due
      {esc(str(first.get("review_date") or ""))}.
    </p>

    <div class="alm-entries alm-entries--holdouts">{"".join(blocks)}</div>
  </div>
</section>
"""


def render_colophon(alm: Almanac, census: Mapping[str, Any]) -> str:
    counts = Counter(r["kind"] for r in alm.records)
    sealed_dates = sorted({str(r["sealed_at"])[:10] for r in alm.records})
    manifest_users = Counter(
        str(r.get("corpus_manifest_hash") or "") for r in alm.records
    )
    manifests: list[tuple[str, str]] = [
        (h, f"read by the prophecy head while composing the slate — {manifest_users[h]} records")
        for h in sorted(manifest_users)
        if h
    ]
    atlas_hash = str(alm.meta.get("manifest_hash") or "")
    if atlas_hash and atlas_hash not in manifest_users:
        manifests.append((atlas_hash, "exported by the Atlas as the ledger tables read here"))
    unhashed = manifest_users.get("", 0)
    genesis = alm.records[0]["prev_hash"]
    tip = alm.records[-1]["record_hash"]
    digest_rows = "".join(
        f'<tr><td class="alm-td--path"><code>{esc(path)}</code></td>'
        f'<td class="alm-td--hash"><code>{esc(digest)}</code></td></tr>'
        for path, digest in alm.digests
    )
    manifest_rows = "".join(
        f'<li><code>{esc(h)}</code><span class="alm-hashes__gloss">{esc(gloss)}</span></li>'
        for h, gloss in manifests
    )
    counts_rows = "".join(
        f'<tr><td>{esc(kind)}</td><td class="alm-td--num">{counts[kind]}</td></tr>'
        for kind in sorted(counts)
    )

    return f"""
<section class="alm-sec alm-sec--colophon" id="colophon">
  <div class="container">
    {section_head("B", "Colophon", "What this edition was built from, what it certifies, and what it deliberately does not contain.", anchor="colophon")}

    <div class="alm-colgrid">
      <div class="alm-col">
        <h3 class="alm-h3">Chain</h3>
        <p class="alm-prose alm-prose--tight">
          The registry verified before this page was rendered: <strong>{alm.chain_count} records,
          contiguous, every <code>record_hash</code> recomputed and every <code>prev_hash</code>
          matched.</strong> The build refuses to run on a chain that does not verify, so the
          existence of this page is itself the statement. Sealing ran
          {esc(sealed_dates[0])}&ndash;{esc(sealed_dates[-1])}.
        </p>
        <dl class="alm-dl">
          <dt>genesis</dt><dd><code>{esc(genesis)}</code></dd>
          <dt>tip</dt><dd><code>{esc(tip)}</code></dd>
        </dl>
        <p class="alm-prose alm-prose--tight">
          Sealed records are never edited. Where this edition adds something to a
          record after the fact — a condition&rsquo;s source, a binding, a resolved
          citation — it lives in <code>{esc(ATTRIBUTIONS.as_posix())}</code>, its own
          append-only file, hashed in the input manifest below.
          {len(alm.attributions)} rows.
        </p>
        <table class="alm-table alm-table--tight">
          <thead><tr><th scope="col">record kind</th><th scope="col" class="alm-td--num">n</th></tr></thead>
          <tbody>{counts_rows}</tbody>
        </table>
      </div>

      <div class="alm-col">
        <h3 class="alm-h3">Corpus</h3>
        <p class="alm-prose alm-prose--tight">
          {len(manifests)} corpus manifests are in play, and they are not a contradiction —
          cards were added between the runs. The {unhashed} holdout predictions carry no
          manifest hash at all: they were transcribed from a research document, not composed
          against a corpus.
        </p>
        <ul class="alm-hashes">{manifest_rows}</ul>
        <dl class="alm-dl">
          <dt>cards in corpus</dt><dd>{esc(alm.meta.get("corpus_cards", "?"))}</dd>
          <dt>prime movers</dt><dd>{len(alm.movers)}</dd>
          <dt>tensions</dt><dd>{len(alm.tensions)}</dd>
          <dt>briefs</dt><dd>{len(alm.briefs)}</dd>
          <dt>atlas export</dt><dd>{esc(alm.meta.get("generated", "?"))}</dd>
        </dl>
      </div>
    </div>

    <h3 class="alm-h3">Input manifest</h3>
    <p class="alm-note">
      SHA-256 over the bytes of every file this edition was built from. The build is a pure
      function of these: no model calls, no network, no clock. Rebuild it with
      <code>uv run python scripts/build_almanac.py</code> and the output is byte-identical.
    </p>
    <div class="alm-tablewrap">
      <table class="alm-table alm-table--tight">
        <thead><tr><th scope="col">input</th><th scope="col">sha-256</th></tr></thead>
        <tbody>{digest_rows}</tbody>
      </table>
    </div>

    <h3 class="alm-h3">What this edition does not contain</h3>
    <div class="alm-absent">
      <p class="alm-absent__item">
        <span class="alm-absent__k">No scores.</span>
        The plan has each Almanac follow a tournament pass and open by grading its predecessor.
        The tournament harness is the six autoresearch nodes, and they are not built. Nothing
        here has been judged, ranked, or run against a rubric.
      </p>
      <p class="alm-absent__item">
        <span class="alm-absent__k">No verdicts.</span>
        The verdict chain is empty. Not one record is due: the earliest review date is
        {esc(min(str(r.get("review_date") or "") for r in alm.records))}, and no window on this
        slate has closed. An almanac that graded itself in its first year would be grading
        nothing.
      </p>
      <p class="alm-absent__item">
        <span class="alm-absent__k">No predecessor.</span>
        This is the first edition, so the self-grading preface the plan asks for has nothing to
        grade. The second edition opens by grading this one — the hashes above are what makes
        that possible, and they are the only thing this edition asks to be judged on.
      </p>
      <p class="alm-absent__item">
        <span class="alm-absent__k">And an incomplete corpus.</span>
        {esc(alm.meta.get("corpus_cards", "?"))} cards of a planned 500. Scoring a slate drawn
        from a corpus with known holes would grade the holes rather than the heads. Deferring
        the tournament until the corpus closes is the reason this edition carries a
        <em>v0</em> and says <em>pre-tournament</em> on its face.
      </p>
    </div>

    <p class="alm-note alm-note--after">
      Set in Spectral, IBM Plex Sans and IBM Plex Mono. Built by
      <code>scripts/build_almanac.py</code> from the Divergence Ledger and the committed Atlas
      exports. Every quantity on this page came from a file listed above; nothing was written
      for effect.
    </p>
  </div>
</section>
"""


_TAG_RE = re.compile(r"<[^>]+>")


def text_length(html_fragment: str) -> int:
    """How much of the page a section actually is, in characters a reader reads.

    Markup and the ephemeris's several hundred SVG elements are stripped first,
    because the rail is a scale for the *book*, and a chart that measured its
    own drawing instructions would be measuring the wrong quantity.
    """
    return len(_TAG_RE.sub("", html_fragment))


def render_rail(stations: Sequence[tuple[str, str, str, str, int, int]]) -> str:
    """The persistent rail: the almanac's own scale bar, for the document.

    The ephemeris draws a rule, drops a tick at each division, and prints the
    projection it used, because a chart that compresses its axis has to say so.
    The rail is the same instrument turned on the page itself: one segment per
    section, each as wide as that section's share of the edition's text, with
    the share printed under it. Section III really is half the book, and the rail
    is the only place that says so before you fall into it.

    The lit segment is the section you are reading — cyan, the page's one hue,
    kept for the reader's own position exactly as the ephemeris keeps it for
    2026. No script: the highlight is a ``:target`` rule, so it follows every
    jump the page can make, and a page opened without a fragment simply has
    nothing lit, which is the truth.
    """
    # Every station is named outright, because the narrow rail shows the
    # numeral alone and a link that reads "III" and nothing else is a riddle.
    cells = [
        '<a class="alm-rail__stn alm-rail__stn--top" href="#main" '
        'aria-label="Back to the head of the edition" '
        'title="Back to the head of the edition"><span class="alm-rail__num" '
        'aria-hidden="true">&uarr;</span><span class="alm-rail__name">top</span></a>'
    ]
    for anchor, numeral, name, abbr, grow, share in stations:
        cells.append(
            f'<a class="alm-rail__stn alm-rail__stn--{esc(anchor)}" href="#{esc(anchor)}" '
            f'style="flex-grow:{grow}" aria-label="Section {esc(numeral)}, {esc(name)}, '
            f'{share} per cent of this edition" '
            f'title="§ {esc(numeral)} · {esc(name)} — {share}% of this edition">'
            f'<span class="alm-rail__num">{esc(numeral)}</span>'
            f'<span class="alm-rail__name">{esc(name)}</span>'
            f'<span class="alm-rail__abbr" aria-hidden="true">{esc(abbr)}</span>'
            f'<span class="alm-rail__pct">{share}%</span></a>'
        )
    return (
        '<nav class="alm-rail" aria-label="Sections of this edition; '
        'segment widths are each section&rsquo;s share of the text">'
        f'<div class="alm-rail__inner">{"".join(cells)}</div></nav>'
    )


# --------------------------------------------------------------------------- #
# Page                                                                         #
# --------------------------------------------------------------------------- #


def stylesheet() -> str:
    return """
    /* Prime Radiant Almanac — page-scoped. Tokens come from ../styles.css.
       The colour budget: cyan marks what is lit, and in this edition almost
       nothing is. Era and tension hues appear exactly where the underlying
       quantity is categorical, and nowhere else. */

    .alm { --alm-gutter: 7.5rem; --alm-measure: 66ch; }
    .alm code { font-family: var(--ff-data); font-size: 0.92em; }

    /* The sticky header is two rows now — the site masthead and the almanac's
       own rail — so every anchor on the page has to land below both. */
    :root { --alm-stick: 5.25rem; }
    html { scroll-padding-top: var(--alm-stick); }
    @media (prefers-reduced-motion: no-preference) {
      html { scroll-behavior: smooth; }
    }

    /* ---------- the rail: a scale bar for the document ---------- */
    /* Same grammar as the ephemeris's own scale — a rule, a tick at each
       division, the projection printed underneath. Here the axis is the book
       and the quantity is text, so a segment is as wide as its section is long.
       It rides inside the masthead rather than beneath it, which is what keeps
       it stuck to the top without a hard-coded offset to go stale. */
    .alm-rail { border-top: var(--hair) solid var(--rule); }
    .alm-rail__inner {
      display: flex; align-items: stretch; max-width: var(--maxw);
      margin: 0 auto; padding: 0 var(--pad);
    }
    .alm-rail__stn {
      flex: 0 1 auto; min-width: 0; display: flex; align-items: baseline;
      gap: 0.5em; padding: 0.34rem 0.6rem 0.38rem; text-decoration: none;
      white-space: nowrap; overflow: hidden; color: var(--ink-mute);
      border-left: var(--hair) solid var(--rule);
      border-top: 2px solid transparent; border-bottom: 2px solid transparent;
      transition: color 0.12s, background 0.12s;
    }
    .alm-rail__stn:last-child { border-right: var(--hair) solid var(--rule); }
    .alm-rail__stn--top { flex: 0 0 auto; }
    .alm-rail__stn:hover, .alm-rail__stn:focus-visible {
      color: var(--ink); background: var(--ground);
    }
    .alm-rail__num {
      font-family: var(--ff-data); font-size: var(--fs-micro); letter-spacing: 0.14em;
      color: var(--ink-soft);
    }
    .alm-rail__name, .alm-rail__abbr {
      font-family: var(--ff-ui); font-size: var(--fs-tiny);
      overflow: hidden; text-overflow: ellipsis;
    }
    .alm-rail__abbr { display: none; }
    .alm-rail__pct {
      font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-faint);
      margin-left: auto; padding-left: 0.5em; font-variant-numeric: tabular-nums;
    }
    /* Where the reader is. Cyan is spent here and on the ephemeris's 2026 mark,
       and nowhere else on the page — it means "you are here" in both. No
       script: :target follows every jump the page can make, and a page opened
       with no fragment lights nothing, which is honest. */
    body:has(#calendar:target)  .alm-rail__stn--calendar,
    body:has(#calendar  :target) .alm-rail__stn--calendar,
    body:has(#lineages:target)  .alm-rail__stn--lineages,
    body:has(#lineages  :target) .alm-rail__stn--lineages,
    body:has(#necrology:target) .alm-rail__stn--necrology,
    body:has(#necrology :target) .alm-rail__stn--necrology,
    body:has(#record:target)    .alm-rail__stn--record,
    body:has(#record   :target) .alm-rail__stn--record,
    body:has(#appendix:target)  .alm-rail__stn--appendix,
    body:has(#appendix  :target) .alm-rail__stn--appendix,
    body:has(#colophon:target)  .alm-rail__stn--colophon,
    body:has(#colophon  :target) .alm-rail__stn--colophon {
      border-top-color: var(--dm-day); color: var(--ink); background: var(--ground);
    }
    body:has(#calendar:target)  .alm-rail__stn--calendar  .alm-rail__num,
    body:has(#calendar  :target) .alm-rail__stn--calendar  .alm-rail__num,
    body:has(#lineages:target)  .alm-rail__stn--lineages  .alm-rail__num,
    body:has(#lineages  :target) .alm-rail__stn--lineages  .alm-rail__num,
    body:has(#necrology:target) .alm-rail__stn--necrology .alm-rail__num,
    body:has(#necrology :target) .alm-rail__stn--necrology .alm-rail__num,
    body:has(#record:target)    .alm-rail__stn--record    .alm-rail__num,
    body:has(#record   :target) .alm-rail__stn--record    .alm-rail__num,
    body:has(#appendix:target)  .alm-rail__stn--appendix  .alm-rail__num,
    body:has(#appendix  :target) .alm-rail__stn--appendix  .alm-rail__num,
    body:has(#colophon:target)  .alm-rail__stn--colophon  .alm-rail__num,
    body:has(#colophon  :target) .alm-rail__stn--colophon  .alm-rail__num {
      color: var(--dm-day);
    }

    /* ---------- in-section jump bars ---------- */
    .alm-jump {
      display: flex; flex-wrap: wrap; align-items: baseline; gap: var(--sp-2) var(--sp-3);
      margin: 0 0 var(--sp-6); padding: var(--sp-3) 0;
      border-top: var(--hair) solid var(--rule);
      border-bottom: var(--hair) solid var(--rule);
    }
    .alm-jump__key {
      font-family: var(--ff-data); font-size: var(--fs-micro); letter-spacing: 0.14em;
      text-transform: uppercase; color: var(--ink-faint); margin-right: var(--sp-2);
      flex: 0 0 auto;
    }
    .alm-jump__to {
      display: inline-flex; align-items: baseline; gap: 0.5em; text-decoration: none;
      color: var(--ink-soft); padding: 0.15em 0.55em;
      border: var(--hair) solid var(--rule); border-left-color: var(--rule-strong);
    }
    .alm-jump__to:hover, .alm-jump__to:focus-visible {
      color: var(--ink); border-color: var(--dm-day);
    }
    .alm-jump__years {
      font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-mute);
      font-variant-numeric: tabular-nums;
    }
    .alm-jump__name { font-family: var(--ff-ui); font-size: var(--fs-tiny); }
    .alm-jump__n { font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-faint); }
    /* The A–Z bar stays with the reader while they scan 250 names. */
    .alm-jump--az {
      position: sticky; top: var(--alm-stick); z-index: 5;
      background: var(--bg); margin-bottom: var(--sp-4); gap: var(--sp-2);
    }
    .alm-jump--az .alm-jump__to {
      font-family: var(--ff-data); font-size: var(--fs-tiny); color: var(--ink-mute);
      min-width: 1.75em; justify-content: center; padding: 0.1em 0.35em;
    }
    .alm-jump--decades .alm-jump__to, .alm-jump--holdouts .alm-jump__to { padding: 0.15em 0.5em; }

    /* ---------- cross-references: the destination wears its section ---------- */
    .alm-xref {
      font-family: var(--ff-ui); font-size: var(--fs-micro); color: var(--ink-mute);
      text-decoration: none; display: inline-flex; align-items: baseline; gap: 0.4em;
      border-bottom: var(--hair) solid transparent;
    }
    .alm-xref:hover, .alm-xref:focus-visible {
      color: var(--dm-day); border-bottom-color: var(--dm-day);
    }
    .alm-xref__sec {
      font-family: var(--ff-data); font-size: 0.9em; letter-spacing: 0.1em;
      color: var(--ink-faint); border: var(--hair) solid var(--rule);
      padding: 0 0.35em; flex: 0 0 auto;
    }
    .alm-xref:hover .alm-xref__sec, .alm-xref:focus-visible .alm-xref__sec {
      border-color: var(--dm-day); color: var(--dm-day);
    }
    .alm-xref--flat { border-bottom: none; }
    .alm-entry__xrefs, .alm-entry__heirs {
      display: flex; flex-wrap: wrap; gap: var(--sp-2) var(--sp-3); align-items: baseline;
      margin: 0 0 var(--sp-2); max-width: 76ch;
    }
    .alm-entry__more { font-family: var(--ff-ui); font-size: var(--fs-micro); color: var(--ink-faint); }
    .alm-desc__card { display: inline-flex; align-items: baseline; gap: var(--sp-2); }
    .alm-desc__sec { margin-left: auto; }
    .alm-parent--unsealed { color: var(--ink-faint); border-bottom: var(--hair) dotted var(--rule); }
    /* A bar on the ephemeris is the record it stands for. */
    .alm-eph__mark { cursor: pointer; }
    .alm-eph__mark:hover line { stroke: var(--dm-day); }
    /* The entry you were sent to, marked on its own date rule. */
    .alm-entry:target { background: var(--ground); }
    .alm-entry:target .alm-entry__when { border-right-color: var(--dm-day); color: var(--dm-day); }
    .alm-censusgrp:target .alm-censusgrp__l, .alm-decade:target .alm-decade__title { color: var(--dm-day); }

    /* ---------- cartouche ---------- */
    .alm-hero { padding: var(--sp-8) 0 var(--sp-7); }
    .alm-cart { text-align: center; padding: var(--sp-6) 0 var(--sp-5); }
    .alm-cart__rule {
      height: 0; margin: 0; border-top: var(--hair) solid var(--rule-strong);
      border-bottom: var(--hair) solid var(--rule); padding-top: 3px;
    }
    .alm-cart__eyebrow {
      font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-mute);
      letter-spacing: 0.22em; text-transform: uppercase; margin: var(--sp-5) 0 var(--sp-4);
    }
    .alm-cart__title {
      font-family: var(--ff-voice); font-weight: 300; font-size: clamp(2.75rem, 9vw, 6rem);
      line-height: 0.94; letter-spacing: -0.02em; margin: 0; color: var(--ink);
    }
    .alm-cart__year {
      font-family: var(--ff-data); font-size: var(--fs-lede); color: var(--ink-mute);
      letter-spacing: 0.42em; margin: var(--sp-3) 0 0; text-indent: 0.42em;
    }
    .alm-cart__stamp {
      font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-faint);
      letter-spacing: 0.16em; text-transform: uppercase; margin: var(--sp-4) 0 var(--sp-5);
    }

    .alm-lede {
      font-family: var(--ff-voice); font-size: var(--fs-lede); line-height: var(--lh-read);
      color: var(--ink-soft); max-width: var(--alm-measure); margin: var(--sp-6) auto 0;
      text-align: center;
    }

    /* ---------- the tour's second lede ---------- */
    /* The armed-fraction figure that used to sit here has moved to the
       appendix. A zero as the page's largest object told the reader the
       edition had failed at something it was not attempting. */
    .alm-lede--second { color: var(--ink-soft); }

    /* ---------- appendix ---------- */
    .alm-sec--appx { border-top: 3px double var(--rule-strong); }
    .alm-appx__part { margin: var(--sp-8) 0 0; }
    .alm-appx__gloss {
      font-family: var(--ff-ui); font-size: var(--fs-tiny); color: var(--ink-mute);
      max-width: 46rem; margin: 0 0 var(--sp-5);
    }
    .alm-h2--appx {
      font-family: var(--ff-voice); font-size: var(--fs-h3); color: var(--ink);
      margin: 0 0 var(--sp-2); padding-bottom: var(--sp-2);
      border-bottom: var(--hair) solid var(--rule-strong);
    }
    .alm-status {
      font-family: var(--ff-voice); font-size: var(--fs-read); line-height: var(--lh-read);
      color: var(--ink-soft); max-width: 54rem; margin: 0 0 var(--sp-6);
      padding: var(--sp-4) var(--sp-5); border-left: 2px solid var(--rule-strong);
      background: var(--surface-sunk, transparent);
    }
    .alm-status strong { color: var(--ink); }
    .alm-binds, .alm-watchcls-list {
      list-style: none; margin: var(--sp-4) 0 var(--sp-6); padding: 0;
    }
    .alm-bind, .alm-watchcls {
      display: grid; grid-template-columns: 3.25rem 1fr; gap: var(--sp-3);
      align-items: baseline; padding: var(--sp-3) 0;
      border-top: var(--hair) solid var(--rule);
    }
    .alm-bind__n, .alm-watchcls__n {
      font-family: var(--ff-data); font-size: var(--fs-base); color: var(--ink);
      font-variant-numeric: tabular-nums; text-align: right;
    }
    .alm-bind__kind, .alm-watchcls__name {
      font-family: var(--ff-ui); font-size: var(--fs-tiny); color: var(--ink-soft);
    }
    .alm-watchcls__eg {
      grid-column: 2; font-family: var(--ff-data); font-size: var(--fs-micro);
      color: var(--ink-faint);
    }
    .alm-groundnotes { list-style: none; margin: var(--sp-4) 0 var(--sp-6); padding: 0; }
    .alm-groundnote {
      padding: var(--sp-3) 0; border-top: var(--hair) solid var(--rule);
      display: grid; gap: var(--sp-2);
    }
    .alm-groundnote code { font-size: var(--fs-micro); color: var(--ink-mute); }
    .alm-groundnote__why {
      font-family: var(--ff-ui); font-size: var(--fs-tiny); color: var(--ink-soft);
    }

    /* ---------- ephemeris ---------- */
    /* The axis carries 10–11px type. Rather than let it shrink to nothing on a
       phone, the drawing keeps its minimum and the page lets it scroll. */
    .alm-eph__fig { margin: var(--sp-7) 0 0; }
    .alm-ephwrap { overflow-x: auto; }
    .alm-eph {
      display: block; width: 100%; min-width: 640px; height: auto;
      background: var(--ground); border: var(--hair) solid var(--rule);
    }
    .alm-eph__tick, .alm-eph__scale, .alm-eph__now {
      font-family: var(--ff-data); fill: var(--ink-mute);
    }
    .alm-eph__tick { font-size: 11px; }
    .alm-eph__scale { font-size: 10px; fill: var(--ink-faint); letter-spacing: 0.06em; }
    .alm-eph__now { font-size: 11px; fill: var(--dm-day); letter-spacing: 0.08em; }
    .alm-eph__fig figcaption, .alm-ribbon figcaption {
      font-family: var(--ff-ui); font-size: var(--fs-tiny); color: var(--ink-mute);
      line-height: 1.55; margin-top: var(--sp-3); max-width: 78ch;
    }
    .alm-eph__cap { color: var(--ink-soft); letter-spacing: 0.06em; text-transform: uppercase;
      font-family: var(--ff-data); font-size: var(--fs-micro); }
    .alm-ribbon { margin: var(--sp-4) 0 0; }
    .alm-ribbon .alm-eph { background: transparent; border: none; border-top: var(--hair) solid var(--rule); }

    /* ---------- contents ---------- */
    .alm-toc { margin: var(--sp-8) 0 0; border-top: var(--hair) solid var(--rule-strong); }
    .alm-toc__title {
      font-family: var(--ff-data); font-size: var(--fs-micro); letter-spacing: 0.2em;
      text-transform: uppercase; color: var(--ink-mute); margin: var(--sp-4) 0 var(--sp-2);
    }
    .alm-toc__list { list-style: none; margin: 0; padding: 0; }
    .alm-toc__list a {
      display: grid; grid-template-columns: 2.5rem minmax(0, 16rem) 1fr; gap: var(--sp-4);
      align-items: baseline; padding: var(--sp-3) 0; text-decoration: none;
      border-top: var(--hair) solid var(--rule); color: var(--ink-soft);
    }
    .alm-toc__list a:hover, .alm-toc__list a:focus-visible { background: var(--ground-raised); color: var(--ink); }
    .alm-toc__num { font-family: var(--ff-data); color: var(--ink-mute); font-size: var(--fs-small); }
    .alm-toc__name { font-family: var(--ff-voice); font-size: var(--fs-read); color: var(--ink); }
    .alm-toc__gloss { font-family: var(--ff-ui); font-size: var(--fs-small); color: var(--ink-mute); }
    .alm-toc__note { max-width: 70ch; margin: 0 0 var(--sp-4); line-height: 1.6; }

    /* ---------- sections ---------- */
    .alm-sec { padding: var(--gap-section) 0 0; }
    .alm-sec__head { border-top: 3px double var(--rule-strong); padding-top: var(--sp-5); margin-bottom: var(--sp-6); }
    .alm-sec__num {
      font-family: var(--ff-data); font-size: var(--fs-tiny); color: var(--dm-day);
      letter-spacing: 0.18em; margin: 0 0 var(--sp-3);
    }
    .alm-sec__title {
      font-family: var(--ff-voice); font-weight: 400; font-size: var(--fs-h2);
      line-height: var(--lh-tight); margin: 0 0 var(--sp-3); color: var(--ink);
    }
    .alm-sec__gloss {
      font-family: var(--ff-ui); font-size: var(--fs-base); color: var(--ink-mute);
      max-width: 72ch; margin: 0; line-height: var(--lh-snug);
    }
    .alm-h3 {
      font-family: var(--ff-voice); font-weight: 500; font-size: var(--fs-h3);
      margin: var(--sp-8) 0 var(--sp-3); color: var(--ink);
    }
    .alm-prose {
      font-family: var(--ff-voice); font-size: var(--fs-read); line-height: var(--lh-read);
      color: var(--ink-soft); max-width: var(--alm-measure); margin: 0 0 var(--sp-5);
    }
    .alm-prose--tight { font-size: var(--fs-base); margin-bottom: var(--sp-4); }
    .alm-prose em { color: var(--ink); font-style: italic; }
    .alm-note {
      font-family: var(--ff-ui); font-size: var(--fs-small); line-height: 1.6;
      color: var(--ink-mute); max-width: 74ch; margin: 0 0 var(--sp-4);
    }
    .alm-note--after { margin-top: var(--sp-5); }
    .alm-key {
      font-family: var(--ff-data); font-size: var(--fs-micro); letter-spacing: 0.12em;
      text-transform: uppercase; color: var(--ink-faint); margin-right: var(--sp-3);
      white-space: nowrap;
    }

    /* ---------- briefs (the only place era hue appears) ---------- */
    .alm-briefs { list-style: none; margin: 0 0 var(--sp-6); padding: 0; display: grid;
      grid-template-columns: repeat(auto-fit, minmax(min(15rem, 100%), 1fr)); gap: var(--sp-4); }
    .alm-brief { border-top: 3px solid var(--rule-strong); padding-top: var(--sp-3); }
    .alm-brief--mm { border-top-color: var(--mm); }
    .alm-brief--dm { border-top-color: var(--dm); }
    .alm-brief--lm { border-top-color: var(--lm); }
    .alm-brief__era {
      font-family: var(--ff-data); font-size: var(--fs-small); color: var(--ink);
      letter-spacing: 0.16em; margin: 0 0 var(--sp-2);
      display: flex; justify-content: space-between;
    }
    .alm-brief__rank { color: var(--ink-faint); letter-spacing: 0.06em; }
    .alm-brief__var { margin: 0 0 var(--sp-2); display: flex; align-items: center; gap: var(--sp-2); flex-wrap: wrap; }
    .alm-brief__var code { color: var(--ink); font-size: var(--fs-small); }
    .alm-brief__cls { font-family: var(--ff-ui); font-size: var(--fs-micro); color: var(--ink-mute); }
    .alm-brief__facts, .alm-brief__used {
      font-family: var(--ff-ui); font-size: var(--fs-tiny); color: var(--ink-mute); margin: 0 0 var(--sp-1);
    }
    .alm-brief__used { color: var(--ink-faint); }

    .alm-glyph { width: 28px; height: 12px; color: var(--ink-mute); flex-shrink: 0; }
    .alm-glyph--mode { width: 32px; }

    .alm-traj { list-style: none; margin: 0 0 var(--sp-5); padding: 0; display: grid;
      grid-template-columns: repeat(auto-fit, minmax(min(17rem, 100%), 1fr)); gap: var(--sp-3) var(--sp-5); }
    .alm-traj__item { display: grid; grid-template-columns: 2.25rem 1fr; gap: var(--sp-2) var(--sp-3);
      align-items: baseline; }
    .alm-traj__name { font-family: var(--ff-data); font-size: var(--fs-tiny); color: var(--ink-soft); }
    .alm-traj__gloss { grid-column: 2; font-family: var(--ff-ui); font-size: var(--fs-micro);
      color: var(--ink-faint); line-height: 1.5; }

    /* ---------- tables ---------- */
    .alm-tablewrap { overflow-x: auto; margin: 0 0 var(--sp-5); }
    .alm-table { width: 100%; border-collapse: collapse; font-family: var(--ff-ui); font-size: var(--fs-small); }
    .alm-table th {
      text-align: left; font-weight: 500; font-family: var(--ff-data);
      font-size: var(--fs-micro); letter-spacing: 0.12em; text-transform: uppercase;
      color: var(--ink-faint); padding: var(--sp-2) var(--sp-3) var(--sp-2) 0;
      border-bottom: var(--hair) solid var(--rule-strong); white-space: nowrap;
    }
    .alm-table td {
      padding: var(--sp-2) var(--sp-3) var(--sp-2) 0; color: var(--ink-soft);
      border-bottom: var(--hair) solid var(--rule); vertical-align: baseline;
    }
    .alm-table tbody tr:hover td { background: var(--ground-raised); }
    .alm-td--num { text-align: right; font-family: var(--ff-data); font-variant-numeric: tabular-nums; white-space: nowrap; }
    .alm-td--var code { color: var(--ink); }
    .alm-td--cls { white-space: nowrap; }
    .alm-cls { display: inline-flex; align-items: center; gap: var(--sp-2); }
    .alm-td--hash code, .alm-td--path code { color: var(--ink-mute); font-size: var(--fs-micro); word-break: break-all; }
    .alm-table--tight td, .alm-table--tight th { font-size: var(--fs-tiny); }

    /* ---------- tension phase bar (the only hot colour) ---------- */
    .alm-phasebar { display: flex; height: 10px; width: 100%; margin: 0 0 var(--sp-3); }
    .alm-phasebar__seg--latent    { background: var(--tension-latent); }
    .alm-phasebar__seg--loading   { background: var(--tension-loading); }
    .alm-phasebar__seg--rupturing { background: var(--tension-rupturing); }
    .alm-phasebar__seg--resolved  { background: var(--tension-resolved); }
    .alm-phaselgs { list-style: none; display: flex; flex-wrap: wrap; gap: var(--sp-5); padding: 0; margin: 0 0 var(--sp-5); }
    .alm-phaselg { display: flex; align-items: center; gap: var(--sp-2);
      font-family: var(--ff-data); font-size: var(--fs-tiny); color: var(--ink-mute); }
    .alm-phaselg__chip { width: 10px; height: 10px; flex-shrink: 0; }
    .alm-phaselg--latent    .alm-phaselg__chip { background: var(--tension-latent); }
    .alm-phaselg--loading   .alm-phaselg__chip { background: var(--tension-loading); }
    .alm-phaselg--rupturing .alm-phaselg__chip { background: var(--tension-rupturing); }
    .alm-phaselg--resolved  .alm-phaselg__chip { background: var(--tension-resolved); }
    .alm-phaselg__n { color: var(--ink-faint); }

    /* ---------- tensions ---------- */
    .alm-tensions { list-style: none; margin: 0; padding: 0; counter-reset: t; }
    .alm-tension { border-top: var(--hair) solid var(--rule); padding: var(--sp-4) 0; }
    .alm-tension__claim {
      font-family: var(--ff-voice); font-size: var(--fs-read); line-height: var(--lh-read);
      color: var(--ink); margin: 0 0 var(--sp-2); max-width: var(--alm-measure);
    }
    .alm-tension__meta, .alm-tension__signal {
      font-family: var(--ff-ui); font-size: var(--fs-tiny); color: var(--ink-mute);
      margin: 0 0 var(--sp-1); display: flex; flex-wrap: wrap; gap: var(--sp-3); align-items: baseline;
    }
    .alm-tension__signal { max-width: 76ch; display: block; }
    .alm-tension__n { color: var(--ink-faint); }
    .alm-kind { font-family: var(--ff-data); color: var(--tension-loading); font-size: var(--fs-micro); }

    /* ---------- card references: provenance is line style ---------- */
    .alm-cardref {
      font-family: var(--ff-data); font-size: 0.88em; color: var(--ink-soft);
      text-decoration: none; border-bottom: var(--hair) solid var(--rule-strong);
      word-break: break-word;
    }
    a.alm-cardref:hover, a.alm-cardref:focus-visible { color: var(--dm-day); border-bottom-color: var(--dm-day); }
    .alm-cardref--nopage { border-bottom-style: dotted; color: var(--ink-mute); }
    .alm-cite {
      font-size: 0.76em; letter-spacing: 0.01em; color: var(--ink-mute);
      border-bottom: none; padding: 0 0.15em; vertical-align: 0.25em;
    }
    .alm-cite::before { content: "["; color: var(--ink-faint); }
    .alm-cite::after  { content: "]"; color: var(--ink-faint); }

    /* ---------- entries: the ledger measure ---------- */
    .alm-entries { margin: 0 0 var(--sp-5); }
    .alm-entry {
      display: grid; grid-template-columns: var(--alm-gutter) 1fr; gap: var(--sp-5);
      border-top: var(--hair) solid var(--rule); padding: var(--sp-5) 0;
      scroll-margin-top: calc(var(--alm-stick) + 1rem);
    }
    .alm-entry:hover { background: var(--ground); }
    .alm-entry__when {
      font-family: var(--ff-data); font-size: var(--fs-base); color: var(--ink);
      text-align: right; margin: 0; font-variant-numeric: tabular-nums;
      letter-spacing: 0.02em; padding-right: var(--sp-4);
      border-right: var(--hair) solid var(--rule);
    }
    /* provenance: how the record's citations were verified */
    .alm-entry--strict .alm-entry__when { border-right-color: var(--rule-strong); }
    .alm-entry--bare   .alm-entry__when { border-right-style: dashed; border-right-color: var(--rule-strong); }
    .alm-entry--holdout .alm-entry__when { border-right: 3px double var(--rule-strong); }
    .alm-entry__body { min-width: 0; }
    .alm-entry__label {
      font-family: var(--ff-voice); font-weight: 500; font-size: var(--fs-lede);
      color: var(--ink); margin: 0 0 var(--sp-2); line-height: var(--lh-snug);
      display: flex; flex-wrap: wrap; align-items: center; gap: var(--sp-3);
    }
    .alm-entry__claim {
      font-family: var(--ff-voice); font-size: var(--fs-read); line-height: var(--lh-read);
      color: var(--ink-soft); margin: 0 0 var(--sp-3); max-width: var(--alm-measure);
    }
    .alm-entry__pron { margin: 0 0 var(--sp-3); padding-left: var(--sp-4);
      border-left: var(--hair) solid var(--rule); }
    .alm-entry__pron p {
      font-family: var(--ff-voice); font-size: var(--fs-base); line-height: var(--lh-read);
      color: var(--ink-mute); margin: 0; max-width: var(--alm-measure);
    }
    .alm-entry__disc, .alm-entry__succ, .alm-entry__target, .alm-entry__key, .alm-entry__forms {
      font-family: var(--ff-ui); font-size: var(--fs-tiny); color: var(--ink-mute);
      margin: 0 0 var(--sp-2); line-height: 1.6; max-width: 76ch;
    }
    .alm-entry__forms { display: flex; flex-wrap: wrap; gap: var(--sp-2); align-items: baseline; }
    .alm-entry__foot {
      display: flex; flex-wrap: wrap; gap: var(--sp-4); align-items: baseline;
      font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-faint);
      margin: var(--sp-3) 0 0;
    }
    .alm-entry__id { color: var(--ink-faint); }
    .alm-entry__src { color: var(--ink-mute); }
    .alm-armed { color: var(--ink-mute); }
    .alm-atlas { color: var(--dm-day); text-decoration: none; border-bottom: var(--hair) solid transparent; }
    .alm-atlas:hover, .alm-atlas:focus-visible { border-bottom-color: var(--dm-day); }
    .alm-prob { font-family: var(--ff-data); color: var(--ink); }

    .alm-chip {
      font-family: var(--ff-data); font-size: var(--fs-micro); letter-spacing: 0.1em;
      text-transform: uppercase; color: var(--ink-mute); border: var(--hair) solid var(--rule-strong);
      padding: 0.15em 0.5em; display: inline-flex; align-items: center; gap: var(--sp-2);
    }
    .alm-chip--sealed { border-style: double; border-width: 3px; }
    /* Domain rides on the entry now that the tour is chronological rather than
       grouped under domain headings. */
    .alm-chip--domain { border-style: dotted; color: var(--ink-faint); }

    .alm-entry__spark { display: inline-flex; align-items: center; gap: var(--sp-2); margin-left: var(--sp-3); }
    .alm-spark { width: 92px; height: 22px; vertical-align: middle; }
    .alm-entry__sparklabel { font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-faint); }

    /* ---------- parents: dashed means it does not exist yet ---------- */
    .alm-parent { font-family: var(--ff-data); font-size: var(--fs-micro); }
    .alm-parent--card { display: inline-flex; align-items: baseline; gap: var(--sp-2); flex-wrap: wrap; }
    .alm-parent--candidate {
      color: var(--ink-mute); text-decoration: none;
      border-bottom: var(--hair) dashed var(--rule-strong); opacity: 0.85;
    }
    .alm-parent--candidate:hover, .alm-parent--candidate:focus-visible { color: var(--dm-day); border-bottom-color: var(--dm-day); opacity: 1; }

    /* ---------- triggers ---------- */
    .alm-trigs { list-style: none; margin: 0 0 var(--sp-3); padding: 0; }
    .alm-trig {
      display: grid; grid-template-columns: 1.1rem 1fr; gap: var(--sp-3);
      align-items: baseline; padding: var(--sp-2) 0;
      border-top: var(--hair) solid var(--graticule);
      font-family: var(--ff-ui); font-size: var(--fs-tiny); color: var(--ink-soft);
    }
    .alm-box { width: 10px; height: 10px; }
    .alm-trig__sig { display: block; }
    .alm-trig__thresh, .alm-trig__vouch, .alm-trig__bind, .alm-trig__ext {
      font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-mute);
      grid-column: 2; display: block; margin-top: var(--sp-1);
    }
    .alm-trig__thresh::before { content: "threshold "; color: var(--ink-faint); }
    .alm-trig__vouch--none { color: var(--ink-faint); font-style: italic; }
    /* A condition the seal could not vouch for is no longer a dead end: it
       carries either the corpus quantity it binds to, or the named class of
       series that could watch it. Both are cursor-help, because the full
       reasoning is in the title attribute and the addendum file. */
    .alm-trig__bind, .alm-trig__ext { cursor: help; }
    .alm-trig__bind { color: var(--ink-soft); border-bottom: var(--hair) solid var(--rule); }
    .alm-trig__ext { color: var(--ink-faint); border-bottom: var(--hair) dashed var(--rule); }

    /* ---------- watchlist ---------- */
    .alm-notice {
      border-left: 3px double var(--tension-loading); padding: var(--sp-4) var(--sp-5);
      margin: 0 0 var(--sp-6); background: var(--ground); max-width: 74ch;
    }
    .alm-notice__title {
      font-family: var(--ff-data); font-size: var(--fs-micro); letter-spacing: 0.2em;
      text-transform: uppercase; color: var(--tension-loading); margin: 0 0 var(--sp-3);
    }
    .alm-notice p {
      font-family: var(--ff-ui); font-size: var(--fs-small); line-height: 1.65;
      color: var(--ink-soft); margin: 0 0 var(--sp-2);
    }
    .alm-notice cite {
      font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-faint);
      font-style: normal; display: block; margin-top: var(--sp-3);
    }
    .alm-watches { list-style: none; margin: 0 0 var(--sp-5); padding: 0; }
    .alm-watch { border-top: var(--hair) solid var(--rule); padding: var(--sp-3) 0; }
    .alm-watch__var { margin: 0 0 var(--sp-2); display: flex; align-items: center; gap: var(--sp-3); flex-wrap: wrap; }
    .alm-watch__var code { color: var(--ink); font-size: var(--fs-small); }
    .alm-watch__cls { display: inline-flex; align-items: center; gap: var(--sp-2);
      font-family: var(--ff-ui); font-size: var(--fs-micro); color: var(--ink-mute); }
    .alm-watch__n { font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-faint); margin-left: auto; }
    .alm-watch__thresh, .alm-watch__who {
      font-family: var(--ff-ui); font-size: var(--fs-tiny); color: var(--ink-mute);
      margin: 0 0 var(--sp-1); line-height: 1.6;
    }
    .alm-watch__who { color: var(--ink-faint); }

    /* ---------- calendar ---------- */
    .alm-band { margin: var(--sp-8) 0 0; }
    .alm-band__head { border-top: var(--hair) solid var(--rule-strong); padding-top: var(--sp-4); }
    .alm-band__years {
      font-family: var(--ff-data); font-size: var(--fs-tiny); color: var(--ink-mute);
      letter-spacing: 0.16em; margin: 0 0 var(--sp-2);
    }
    .alm-band__title {
      font-family: var(--ff-voice); font-weight: 400; font-size: var(--fs-h3); color: var(--ink);
      margin: 0 0 var(--sp-3); display: flex; flex-wrap: wrap; align-items: baseline; gap: var(--sp-4);
      text-transform: capitalize;
    }
    .alm-band__reg, .alm-band__n {
      font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-mute);
      letter-spacing: 0.1em; text-transform: uppercase;
    }
    .alm-band__gloss {
      font-family: var(--ff-ui); font-size: var(--fs-small); line-height: 1.65;
      color: var(--ink-mute); max-width: 74ch; margin: 0;
    }
    .alm-band__gloss em { color: var(--ink-soft); }
    .alm-band__domains {
      font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-faint);
      margin: var(--sp-2) 0 0;
    }

    /* ---------- descents: the elbow is the edge ---------- */
    .alm-forest { margin: var(--sp-4) 0 0; }
    .alm-desc--d0 {
      border-top: var(--hair) solid var(--rule-strong); padding: var(--sp-5) 0 var(--sp-4);
    }
    .alm-desc__from {
      font-family: var(--ff-ui); font-size: var(--fs-micro); color: var(--ink-mute);
      margin: 0 0 var(--sp-3); display: flex; flex-wrap: wrap; gap: var(--sp-2);
      align-items: baseline;
    }
    .alm-desc__lead {
      font-family: var(--ff-voice); font-style: italic; font-size: var(--fs-tiny);
      color: var(--ink-faint); margin: 0 0 var(--sp-2);
    }
    .alm-desc__row {
      display: flex; flex-wrap: wrap; gap: var(--sp-3); align-items: baseline; margin: 0;
      font-family: var(--ff-ui); font-size: var(--fs-tiny); max-width: 54rem;
    }
    .alm-desc__when { font-family: var(--ff-data); color: var(--ink-mute); font-variant-numeric: tabular-nums; }
    .alm-desc__name { font-family: var(--ff-voice); font-size: var(--fs-base); color: var(--ink);
      text-decoration: none; border-bottom: var(--hair) solid transparent; }
    .alm-desc__name:hover, .alm-desc__name:focus-visible { color: var(--dm-day); border-bottom-color: var(--dm-day); }
    .alm-desc__band { font-family: var(--ff-data); font-size: var(--fs-micro);
      color: var(--ink-faint); letter-spacing: 0.1em; text-transform: uppercase; }
    .alm-desc__claim {
      font-family: var(--ff-voice); font-size: var(--fs-tiny); color: var(--ink-soft);
      max-width: 42rem; margin: var(--sp-2) 0 0;
    }
    .alm-desc__kids { margin-left: var(--sp-4); padding-left: var(--sp-5);
      border-left: var(--hair) solid var(--rule-strong); margin-top: var(--sp-4); }
    .alm-desc__kids > .alm-desc { position: relative; padding-top: var(--sp-2); }
    .alm-desc__kids > .alm-desc::before {
      content: ""; position: absolute; left: calc(-1 * var(--sp-5)); top: 1.05em;
      width: var(--sp-4); border-top: var(--hair) solid var(--rule-strong);
    }

    /* ---------- the census lookup ---------- */
    /* 250 machines is a reference work, not a list, so the lookup is open by
       default and filed under its initials — a disclosure triangle in front of
       the only finding aid in the section was the navigation problem, not the
       solution. */
    .alm-censusbox {
      margin: var(--sp-6) 0; border-top: var(--hair) solid var(--rule-strong);
      border-bottom: var(--hair) solid var(--rule-strong); padding: var(--sp-3) 0;
    }
    .alm-censusbox__sum {
      font-family: var(--ff-ui); font-size: var(--fs-tiny); color: var(--ink-soft);
      margin: 0 0 var(--sp-3); max-width: 74ch;
    }
    .alm-censusgrp { margin: 0 0 var(--sp-4); scroll-margin-top: calc(var(--alm-stick) + 2.5rem); }
    .alm-censusgrp__l {
      display: flex; align-items: baseline; gap: var(--sp-3);
      font-family: var(--ff-data); font-size: var(--fs-small); color: var(--ink);
      letter-spacing: 0.2em; margin: 0; padding-bottom: var(--sp-1);
      border-bottom: var(--hair) solid var(--rule-strong);
    }
    .alm-censusgrp__n { color: var(--ink-faint); font-size: var(--fs-micro); letter-spacing: 0; }
    .alm-censusgrp__back {
      margin-left: auto; font-family: var(--ff-data); font-size: var(--fs-micro);
      letter-spacing: 0.08em; color: var(--ink-faint); text-decoration: none;
    }
    .alm-censusgrp__back:hover, .alm-censusgrp__back:focus-visible { color: var(--dm-day); }
    .alm-censuslist {
      list-style: none; margin: var(--sp-2) 0 var(--sp-2); padding: 0;
      display: grid; grid-template-columns: repeat(auto-fit, minmax(min(20rem, 100%), 1fr));
      gap: 0 var(--sp-5);
    }
    .alm-census {
      display: grid; grid-template-columns: 1fr auto auto; gap: var(--sp-3);
      align-items: baseline; padding: var(--sp-2) 0;
      border-top: var(--hair) solid var(--rule);
    }
    .alm-census__name {
      font-family: var(--ff-ui); font-size: var(--fs-micro); color: var(--ink);
      text-decoration: none; border-bottom: var(--hair) solid transparent;
    }
    .alm-census__name:hover, .alm-census__name:focus-visible {
      color: var(--dm-day); border-bottom-color: var(--dm-day);
    }
    .alm-census__range {
      font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-mute);
      font-variant-numeric: tabular-nums;
    }
    .alm-census__mode {
      font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-faint);
      display: inline-flex; gap: 0.3em; align-items: center;
    }

    /* ---------- necrology ---------- */
    .alm-modes { list-style: none; margin: 0 0 var(--sp-4); padding: 0; display: grid;
      grid-template-columns: repeat(auto-fit, minmax(min(16rem, 100%), 1fr)); gap: var(--sp-4); }
    .alm-mode { border-top: var(--hair) solid var(--rule); padding-top: var(--sp-3);
      display: grid; grid-template-columns: 2.5rem 1fr auto; gap: var(--sp-2) var(--sp-3); align-items: baseline; }
    .alm-mode__glyph { color: var(--ink-mute); }
    .alm-mode__name { font-family: var(--ff-data); font-size: var(--fs-small); color: var(--ink); }
    .alm-mode__n { font-family: var(--ff-data); font-size: var(--fs-tiny); color: var(--ink-faint); }
    .alm-mode__gloss { grid-column: 2 / -1; font-family: var(--ff-ui); font-size: var(--fs-tiny);
      color: var(--ink-mute); line-height: 1.55; }
    .alm-decade { margin: var(--sp-7) 0 0; }
    .alm-decade__title {
      font-family: var(--ff-data); font-size: var(--fs-tiny); letter-spacing: 0.16em;
      text-transform: uppercase; color: var(--ink-soft); margin: 0 0 var(--sp-2);
      border-bottom: var(--hair) solid var(--rule-strong); padding-bottom: var(--sp-2);
      display: flex; justify-content: space-between;
    }
    .alm-decade__n { color: var(--ink-faint); }

    /* ---------- holdouts ---------- */
    .alm-hold__crit, .alm-hold__bands { margin: 0 0 var(--sp-3); padding-left: var(--sp-5);
      font-family: var(--ff-ui); font-size: var(--fs-tiny); color: var(--ink-mute); line-height: 1.7; }
    .alm-hold__crit code, .alm-hold__bands code { color: var(--ink-soft); }
    .alm-hold__rel, .alm-hold__val { font-family: var(--ff-data); color: var(--ink); }
    .alm-hold__unit, .alm-hold__note { color: var(--ink-faint); }

    /* ---------- quotes ---------- */
    .alm-quote { margin: var(--sp-6) 0; padding: 0 0 0 var(--sp-5);
      border-left: 3px double var(--rule-strong); max-width: 70ch; }
    .alm-quote blockquote { margin: 0; }
    .alm-quote p {
      font-family: var(--ff-voice); font-style: italic; font-size: var(--fs-lede);
      line-height: var(--lh-read); color: var(--ink); margin: 0 0 var(--sp-3);
    }
    .alm-quote--verse p { font-style: normal; font-size: var(--fs-read); line-height: 1.9; }
    .alm-quote figcaption {
      font-family: var(--ff-data); font-size: var(--fs-micro); color: var(--ink-faint);
      line-height: 1.7; display: grid; gap: var(--sp-2);
    }
    .alm-quote__line { display: flex; flex-wrap: wrap; gap: var(--sp-3); align-items: baseline; }
    .alm-quote__cards { display: flex; flex-wrap: wrap; gap: var(--sp-2); align-items: baseline; }
    .alm-quote__head { color: var(--ink-mute); letter-spacing: 0.14em; text-transform: uppercase; }
    .alm-quote__q { font-family: var(--ff-ui); color: var(--ink-mute); }

    /* ---------- colophon ---------- */
    .alm-sec--colophon { padding-bottom: var(--sp-8); }
    .alm-colgrid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(20rem, 100%), 1fr)); gap: var(--sp-7); margin-bottom: var(--sp-6); }
    .alm-dl { display: grid; grid-template-columns: max-content 1fr; gap: var(--sp-2) var(--sp-4);
      margin: 0 0 var(--sp-4); font-size: var(--fs-tiny); }
    .alm-dl dt { font-family: var(--ff-data); color: var(--ink-faint); letter-spacing: 0.1em; text-transform: uppercase; }
    .alm-dl dd { margin: 0; font-family: var(--ff-data); color: var(--ink-soft); word-break: break-all; }
    .alm-hashes { list-style: none; margin: 0 0 var(--sp-4); padding: 0; }
    .alm-hashes li { font-size: var(--fs-micro); color: var(--ink-mute); word-break: break-all; margin-bottom: var(--sp-3); }
    .alm-hashes__gloss { display: block; font-family: var(--ff-ui); color: var(--ink-faint);
      word-break: normal; margin-top: var(--sp-1); }
    .alm-absent { max-width: 74ch; }
    .alm-absent__item {
      font-family: var(--ff-voice); font-size: var(--fs-base); line-height: var(--lh-read);
      color: var(--ink-soft); margin: 0 0 var(--sp-4); padding-left: var(--sp-5);
      border-left: var(--hair) dashed var(--rule-strong);
    }
    .alm-absent__k { font-family: var(--ff-data); font-size: var(--fs-tiny); letter-spacing: 0.08em;
      text-transform: uppercase; color: var(--ink); margin-right: var(--sp-2); }

    /* ---------- narrow ---------- */
    /* The rail sheds a layer at a time rather than wrapping: a nav that wraps
       to two rows on a phone eats the viewport it was meant to help you move
       around in. Full name → abbreviation → numeral alone, and the numeral
       alone is what the running heads of the book say anyway. */
    @media (max-width: 62rem) {
      .alm-rail__pct { display: none; }
    }
    @media (max-width: 52rem) {
      .alm-rail__name { display: none; }
      .alm-rail__abbr { display: block; }
      .alm-rail__stn--top .alm-rail__name { display: none; }
    }
    @media (max-width: 34rem) {
      :root { --alm-stick: 4.75rem; }
      .alm-rail__abbr { display: none; }
      /* Numerals alone now, so each one sits in the middle of its segment and
         the rail reads as what it is: a scale with six divisions. */
      .alm-rail__stn { padding-left: 0.5rem; padding-right: 0.5rem; justify-content: center; }
      .alm-rail__inner { padding: 0 calc(var(--pad) / 2); }
      .alm-jump { gap: var(--sp-2); }
    }

    @media (max-width: 46rem) {
      .alm { --alm-gutter: 100%; }
      .alm-desc__sec { margin-left: 0; }
      .alm-entry { grid-template-columns: 1fr; gap: var(--sp-2); }
      .alm-entry__when { text-align: left; border-right: none; padding-right: 0;
        border-bottom: var(--hair) solid var(--rule); padding-bottom: var(--sp-2); }
      .alm-entry--bare .alm-entry__when { border-bottom-style: dashed; }
      .alm-entry--holdout .alm-entry__when { border-bottom: 3px double var(--rule-strong); }
      .alm-entry:target .alm-entry__when { border-bottom-color: var(--dm-day); }
      .alm-toc__list a { grid-template-columns: 1.75rem 1fr; }
      .alm-toc__gloss { grid-column: 2; }
      .alm-desc__kids { margin-left: var(--sp-2); padding-left: var(--sp-4); }
      .alm-census { grid-template-columns: 1fr auto; }
      .alm-census__mode { grid-column: 1 / -1; }
      .alm-bind, .alm-watchcls { grid-template-columns: 2.5rem 1fr; }
      .alm-status { padding-left: var(--sp-3); }
    }

    @media (prefers-reduced-motion: reduce) {
      .alm * { transition: none !important; }
    }
"""


def render(alm: Almanac) -> str:
    linker = Linker(alm)
    census = trigger_census(alm)
    refs = crossrefs(alm, linker, census)
    # Reading order: the tour first, the instrument last. The predicted
    # machines are what this edition is for; the armed-fraction reading is how
    # it will be graded, which is a second-edition concern.
    rendered = {
        "calendar": render_calendar(alm, linker, refs),
        "lineages": render_lineages(alm, linker, refs),
        "necrology": render_necrology(alm, linker, refs),
        "record": render_record(alm, linker),
        "appendix": render_appendix(alm, linker, census, refs),
        "colophon": render_colophon(alm, census),
    }
    # The rail's geometry is measured off the sections it points at, so it is
    # built last and printed first.
    lengths = {anchor: text_length(rendered[anchor]) for anchor, _, _, _ in SECTIONS}
    total = sum(lengths.values()) or 1
    stations = [
        (
            anchor,
            numeral,
            name,
            abbr,
            round(lengths[anchor] * 1000 / total),
            round(lengths[anchor] * 100 / total),
        )
        for anchor, numeral, name, abbr in SECTIONS
    ]
    rail = render_rail(stations)
    body = render_hero(alm, census) + "".join(
        rendered[anchor] for anchor, _, _, _ in SECTIONS
    )
    generated = esc(alm.meta.get("generated", ""))
    description = (
        f"The Prime Radiant Almanac, {EDITION}: {len(alm.emergence)} sealed emergence "
        f"windows, {len(alm.terminations)} termination windows and {len(alm.holdouts)} "
        f"holdout predictions on the Divergence Ledger — unscored, pre-tournament."
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>The Almanac, {EDITION_ROMAN} · Prime Radiant</title>
  <meta name="description" content="{esc(description)}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Spectral:ital,wght@0,300;0,400;0,600;1,400&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../styles.css">
  <style>{stylesheet()}  </style>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>

  <header class="masthead">
    <div class="masthead__inner">
      <a class="masthead__home" href="/">
        <span class="masthead__mark" aria-hidden="true">
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
            <circle cx="10" cy="10" r="9" stroke="currentColor" stroke-width="1"/>
            <circle cx="10" cy="10" r="4.5" stroke="currentColor" stroke-width="1" opacity="0.55"/>
            <circle cx="10" cy="10" r="1.5" fill="currentColor"/>
          </svg>
        </span>
        <span class="masthead__project">Prime Radiant</span>
      </a>
      <nav class="masthead__nav" aria-label="Site">
        <a href="/atlas/">Atlas</a>
        <a href="/almanac/" class="masthead__nav--primary" aria-current="page">Almanac</a>
        <a href="/inquiry/">Inquiry</a>
        <a href="/legend/">Legend</a>
        <a href="/phase-1/cards/">Cards</a>
        <a href="/log/">Log</a>
      </nav>
    </div>
    {rail}
  </header>

  <main id="main" class="alm">{body}  </main>

  <footer class="page-footer">
    <div class="container">
      <p class="page-footer__line readout">
        Prime Radiant
        <span class="page-footer__dot">·</span>
        The Almanac, {EDITION_ROMAN}
        <span class="page-footer__dot">·</span>
        {len(alm.records)} sealed records, chain verified
        <span class="page-footer__dot">·</span>
        v0 · unscored · {generated}
      </p>
    </div>
  </footer>

</body>
</html>
"""


# --------------------------------------------------------------------------- #
# Entry point                                                                  #
# --------------------------------------------------------------------------- #


def build(root: Path | str = REPO_ROOT) -> str:
    """The whole page as a string. Pure: same inputs, same bytes."""
    return render(load(Path(root)))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=str(REPO_ROOT), help="repo root to build from")
    parser.add_argument("--out", default=None, help="output path (default site/almanac/index.html)")
    parser.add_argument(
        "--check",
        action="store_true",
        help="do not write; exit 1 if the output would differ from what is on disk",
    )
    args = parser.parse_args(argv)

    root = Path(args.root)
    out = Path(args.out) if args.out else root / OUTPUT
    page = build(root)

    if args.check:
        if not out.exists():
            print(f"{out} does not exist", file=sys.stderr)
            return 1
        current = out.read_text(encoding="utf-8")
        if current != page:
            print(f"{out} is stale — rebuild with scripts/build_almanac.py", file=sys.stderr)
            return 1
        print(f"{out} is current ({len(page):,} bytes)")
        return 0

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out} ({len(page):,} bytes)")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
