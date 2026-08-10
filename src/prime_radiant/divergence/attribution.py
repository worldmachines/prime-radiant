"""Attribution addendum for the Divergence Ledger — sourcing the prose triggers.

The problem this solves
-----------------------
Every sealed record carries a trigger set: the conditions under which its claim
would come true. Some of those conditions are written against something the
trunk measures (a prime mover, a named tension) and the seal records a
``vouched_by``. The rest are prose observables — "a supply-chain shock", "a
court ruling", "a codified regulatory class" — and the first Almanac printed
them with no source and no binding, under a line that amounted to a shrug:
*no series in this corpus can see them*.

That is true and useless. It tells a reader the instrument has a blind spot
without telling them what would fix it.

Why this is a sidecar and not a fix in place
--------------------------------------------
Sealed records are immutable. ``registry.jsonl`` is a hash chain: each record's
``record_hash`` covers its own content and its predecessor, so editing a trigger
in place would break every hash after it. Re-sealing would be worse — it would
mean the ledger quietly rewrote a prophecy after the fact, which is exactly the
failure mode the chain exists to prevent.

So this module writes a *separate* append-only file, ``attributions.jsonl``,
keyed by ``(entry_id, condition_index)``. Nothing in the registry is touched or
needs to be. The addendum can be rebuilt, extended and corrected freely; the
sealed record it points at cannot.

What each attribution carries
-----------------------------
a. **Its source record, named.** Label, kind, seq, brief, and when it was
   sealed. A condition is never orphaned prose again — you can always see whose
   claim it supports.
b. **A corpus binding, where one honestly exists.** Many "prose" conditions
   paraphrase quantities the corpus already knows: a signal reading *"a decline
   in the capture_resistance_index"* is a state variable in 226 snapshots, and
   several signals are literally a tension id the composer pasted into the wrong
   field. Those bind, with the method that found them recorded so a reader can
   judge the match.
c. **Otherwise, the named class of series that could watch it.** A condition
   about a court ruling wants court dockets; one about interchange revenue wants
   corporate filings. Naming the series turns the gap into a shopping list — the
   next person to widen the instrument knows what to go and get.

The binding is deliberately conservative. A guessed binding is worse than an
honest external, because it would let the Almanac claim corpus support that does
not exist. Everything here is either a literal identifier match, an exact
quantity-name match, or a strong overlap against a rupture signal the corpus
actually records — and the method is always printed.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from .register import default_registry_path

__all__ = [
    "AttributionCorpus",
    "load_attribution_corpus",
    "attribution_key",
    "build_attributions",
    "write_attributions",
    "load_attributions",
    "attribution_summary",
    "default_attributions_path",
]


def default_attributions_path(registry_path: Path | str | None = None) -> Path:
    """The addendum lives beside the registry it annotates."""
    registry = Path(registry_path) if registry_path else default_registry_path()
    return registry.parent / "attributions.jsonl"


# --------------------------------------------------------------------------- #
# What the corpus can actually see                                             #
# --------------------------------------------------------------------------- #


@dataclass
class AttributionCorpus:
    """The corpus facts a binding may be made against — and nothing else."""

    #: State-variable name -> number of snapshots that record it.
    state_variables: dict[str, int] = field(default_factory=dict)
    #: State-variable name -> the card ids whose snapshots carry it.
    variable_cards: dict[str, set[str]] = field(default_factory=dict)
    #: Prime-mover variable -> the mover ids tracking it.
    mover_ids: dict[str, list[str]] = field(default_factory=dict)
    #: Prime-mover id -> the machine ids it is measured over.
    mover_machines: dict[str, set[str]] = field(default_factory=dict)
    #: Tension id -> its record (kind, phase, claim, rupture_signal, machines).
    tensions: dict[str, dict[str, Any]] = field(default_factory=dict)
    #: Machine id -> tension ids recorded against it.
    tensions_by_machine: dict[str, list[str]] = field(default_factory=dict)
    #: Every card id in the corpus.
    card_ids: set[str] = field(default_factory=set)
    #: Card id -> display name.
    card_names: dict[str, str] = field(default_factory=dict)


def load_attribution_corpus(db_path: Path | str) -> AttributionCorpus:
    """Read the quantities, tensions and cards a binding may point at."""
    import duckdb

    corpus = AttributionCorpus()
    conn = duckdb.connect(str(db_path), read_only=True)
    try:
        for card_id, name, payload in conn.execute(
            "SELECT id, name, payload FROM cards"
        ).fetchall():
            corpus.card_ids.add(card_id)
            corpus.card_names[card_id] = name or card_id
            try:
                doc = json.loads(payload) if isinstance(payload, str) else (payload or {})
            except json.JSONDecodeError:
                continue
            for snapshot in doc.get("phase_snapshots") or []:
                for variable in snapshot.get("state_variables") or []:
                    key = str(variable.get("name") or "").strip()
                    if not key:
                        continue
                    corpus.state_variables[key] = corpus.state_variables.get(key, 0) + 1
                    corpus.variable_cards.setdefault(key, set()).add(card_id)

        for mover_id, var, machines in conn.execute(
            "SELECT id, var, machine_ids FROM prime_movers"
        ).fetchall():
            corpus.mover_ids.setdefault(str(var), []).append(str(mover_id))
            corpus.mover_machines[str(mover_id)] = set(_as_list(machines))

        for tid, machines, kind, claim, rupture, phase in conn.execute(
            "SELECT id, machines, kind, claim, rupture_signal, phase FROM tensions"
        ).fetchall():
            owners = _as_list(machines)
            corpus.tensions[str(tid)] = {
                "id": str(tid),
                "kind": kind,
                "phase": phase,
                "claim": claim,
                "rupture_signal": rupture,
                "machines": owners,
            }
            for machine in owners:
                corpus.tensions_by_machine.setdefault(str(machine), []).append(str(tid))
    finally:
        conn.close()
    return corpus


def _as_list(value: Any) -> list[str]:
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            return []
        return [str(v) for v in parsed] if isinstance(parsed, list) else []
    if isinstance(value, (list, tuple)):
        return [str(v) for v in value]
    return []


# --------------------------------------------------------------------------- #
# The watcher table — what could see a condition the corpus cannot             #
# --------------------------------------------------------------------------- #
#
# Each entry is (series class, matching keywords, real example series). The
# examples matter: "court records" is a category, "PACER" is something a person
# can go and fetch on a Tuesday. The table is ordered — the first class whose
# keywords hit wins — so the more specific institutional classes are listed
# before the broad economic ones, which would otherwise swallow them.

WATCHER_CLASSES: tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...] = (
    (
        "court and docket records",
        (
            # Multiword forms are listed as well as their parts: scoring is by
            # matched-keyword length, so an event named precisely ("supreme
            # court ruling") must be able to outweigh the subject it is about
            # ("algorithmic curation"), which belongs to another class.
            "supreme court", "constitutional court", "court ruling",
            "court order", "judicial ruling", "judicial supremacy",
            "court", "judicial", "ruling", "litigation", "lawsuit", "probate",
            "bankruptcy filing", "antitrust case", "injunction", "plaintiff",
            "tribunal", "arbitration", "indict", "legal deadlock", "settlements",
        ),
        (
            "US PACER federal dockets",
            "CJEU + national supreme-court case registries",
            "aggregate settlement disclosures",
        ),
    ),
    (
        "legislative and regulatory trackers",
        (
            "legislat", "statute", "repeal", "enactment", "regulat", "directive",
            "mandate", "codif", "policy framework", "compliance", "reclassif",
            "tax-exempt", "ordinance", "licensing", "charter", "section 230",
            "act of", "bill ", "ratif", "treaty", "accord", "zoning",
        ),
        (
            "Congress.gov and EUR-Lex",
            "national gazettes and official journals",
            "OECD regulatory-restrictiveness databases",
        ),
    ),
    (
        "internet measurement and standards-body records",
        (
            "dns", "routing", "bgp", "icann", "iana", "root zone", "backbone",
            "protocol", "rfc", "ietf", "w3c", "latency", "bandwidth", "packet",
            "interoperab", "standardis", "standardiz", "open-weight",
        ),
        (
            "RIPE Atlas and CAIDA topology probes",
            "IANA root-zone change log",
            "IETF datatracker and W3C recommendation history",
        ),
    ),
    (
        "energy-system and grid-operator data",
        (
            "grid", "electricity", "kwh", "megawatt", "ferc", "utility",
            "renewable", "power generation", "energy throughput", "load-shed",
            "blackout", "grid frequency", "puc",
        ),
        (
            "EIA and ENTSO-E operator telemetry",
            "balancing-authority frequency records",
            "national transmission-operator incident logs",
        ),
    ),
    (
        "climate and environmental monitoring",
        (
            "climate", "temperature", "wet-bulb", "emission", "sea level",
            "drought", "weather", "watershed", "ecolog", "biodiversity",
            "rewilding", "resource condition", "water scarcity", "wildfire",
            "carbon",
        ),
        (
            "ERA5 / Copernicus reanalysis",
            "NOAA and national meteorological archives",
            "Natural Resource Condition Assessments",
        ),
    ),
    (
        "labour-market and job-posting series",
        (
            "job posting", "employment", "labour", "labor", "wage", "hiring",
            "workforce", "gig-labor", "gig labour", "degree", "credential",
            "apprentice", "skill-transmission", "payroll", "occupational",
        ),
        (
            "national labour-force surveys",
            "Lightcast / Indeed job-posting corpora",
            "BLS occupational employment statistics",
        ),
    ),
    (
        "code-hosting and package-registry telemetry",
        (
            "github", "stack overflow", "repositor", "commit", "open-source",
            "open source", "pull request", "maintainer", "package registry",
            "contribution", "codebase",
        ),
        (
            "GH Archive public event stream",
            "package-registry download logs (npm, PyPI, crates.io)",
            "Stack Exchange data dumps",
        ),
    ),
    (
        "bibliometric and preprint series",
        (
            "paper", "preprint", "citation", "arxiv", "journal", "publication",
            "open-access", "peer review", "research output", "embargo",
            "scholarly",
        ),
        (
            "OpenAlex works index",
            "arXiv submission logs",
            "Crossref DOI registrations",
        ),
    ),
    (
        "patent, trademark and IP-office records",
        ("patent", "trademark", "copyright", "intellectual property", "ip regime"),
        ("USPTO and EPO full-text registers", "WIPO Global Brand Database"),
    ),
    (
        "demographic, migration and census series",
        (
            "population", "migration", "demograph", "birth", "mortality",
            "census", "residency", "citizenship", "refugee", "urbanis",
            "urbaniz", "visitor", "household",
        ),
        (
            "UN World Population Prospects",
            "national census and civil-registration returns",
            "UNHCR displacement statistics",
        ),
    ),
    (
        "trade, customs and supply-chain series",
        (
            "supply chain", "supply-chain", "export control", "tariff",
            "customs", "shipment", "import", "freight", "port", "sanction",
            "embargo", "chokepoint", "commodity", "semiconductor fab",
        ),
        (
            "UN Comtrade bilateral flows",
            "national customs declaration series",
            "Lloyd's List port-call and AIS tracking",
        ),
    ),
    (
        "electoral and governance records",
        (
            "election", "referendum", "parliament", "coalition", "executive "
            "branch", "proxy voting", "legitimacy of", "sovereign state formally",
            "governance body", "member states", "vote",
        ),
        (
            "national electoral-commission returns",
            "V-Dem governance indicators",
            "Inter-Parliamentary Union records",
        ),
    ),
    (
        "religious and membership registries",
        (
            "church", "diocesan", "monastic", "congregation", "ordination",
            "parish", "sangha", "pastoral", "religious", "liturg", "dāna",
            "dana-based",
        ),
        (
            "Annuario Pontificio diocesan returns",
            "national religious-affiliation census items",
            "monastic order membership rolls",
        ),
    ),
    (
        "platform telemetry and audience measurement",
        (
            "user", "engagement", "attention", "content moderation",
            "algorithmic curation", "feed", "subscriber", "audience", "dau",
            "mau", "model deployment", "inference", "recommendation",
            "cross-platform",
        ),
        (
            "platform transparency reports (DSA Art. 42, GDPR Art. 30)",
            "Similarweb / Comscore audience panels",
            "app-store ranking and install telemetry",
        ),
    ),
    (
        "standards, metrology and notation records",
        (
            "notation", "calendar", "iso ", "calibration", "certification",
            "accreditation", "unit of measure", "standards bodies",
            "material-identity passport",
        ),
        (
            "ISO/IEC standards catalogue",
            "BIPM and national metrology institutes",
            "style-guide and scholarly-notation corpora",
        ),
    ),
    (
        "financial market and corporate-filing data",
        (
            "revenue", "valuation", "market cap", "bid-ask", "spread", "s&p",
            "gmv", "interchange", "balance sheet", "bond", "equity", "capital",
            "insolvency", "pension", "gdp", "inflation", "phillips curve",
            "opex", "earnings", "float", "settlement volume", "transaction "
            "volume", "basel", "liquidity", "premium", "debt", "fiscal",
            "tax receipts", "funding", "lease", "clearinghouse", "asset",
        ),
        (
            "SEC EDGAR corporate filings",
            "BIS and IMF international financial statistics",
            "exchange tick and settlement-volume data",
        ),
    ),
)

#: When no keyword hits, the record's own domain still names a plausible class.
#: A shrug is the one answer this module is not allowed to give.
DOMAIN_FALLBACK: dict[str, tuple[str, tuple[str, ...]]] = {
    "tech": (
        "platform telemetry and standards-body records",
        ("platform transparency reports", "standards-body publication history"),
    ),
    "politics": (
        "legislative and regulatory trackers",
        ("national gazettes and official journals", "V-Dem governance indicators"),
    ),
    "economy": (
        "financial market and corporate-filing data",
        ("SEC EDGAR corporate filings", "BIS and IMF statistics"),
    ),
    "ecology": (
        "climate and environmental monitoring",
        ("ERA5 / Copernicus reanalysis", "national resource condition assessments"),
    ),
    "culture": (
        "survey, media-content and membership series",
        ("World Values Survey", "media-content and archive corpora"),
    ),
}

#: Terminations carry no domain; their subject is an institution under strain,
#: and the honest generic watcher is the institutional-record class.
DEFAULT_FALLBACK = (
    "institutional reporting and archival records",
    ("annual reports and regulatory filings of the named institution",
     "sectoral statistical yearbooks"),
)


# --------------------------------------------------------------------------- #
# Matching                                                                     #
# --------------------------------------------------------------------------- #

_TENSION_RE = re.compile(r"\btn:[a-z]+:[A-Za-z0-9_.\-]+:[0-9a-f]{6,}\b")
_CARD_RE = re.compile(r"\b(?:machine|place):[A-Za-z0-9_.\-]+\b")
_CANDIDATE_RE = re.compile(r"\bfuture:(?:near|mid|far|termination):[A-Za-z0-9_.\-]+\b")
_WORD_RE = re.compile(r"[a-z0-9]+")

#: Tension kinds are a small closed vocabulary and appear verbatim in signals.
TENSION_KINDS = (
    "coupling_divergence",
    "heretic_incubation",
    "legitimacy_debt",
    "telos_flow_contradiction",
    "zombie_load_bearing",
)

#: Jaccard floor for calling a prose signal a paraphrase of a rupture signal.
#: Tuned high on purpose: a weak overlap binding would let the Almanac claim
#: corpus support that is really just shared English.
RUPTURE_OVERLAP_FLOOR = 0.45

_STOPWORDS = frozenset(
    """a an the of in on to for and or by with as at from is are be been being
    that this these those it its their his her our your they we you i not no
    than then which who whom whose what when where how why into over under
    between across through during before after above below up down out off
    again further once here there all any both each few more most other some
    such only own same so too very can will just should now""".split()
)


def _tokens(text: str) -> set[str]:
    return {w for w in _WORD_RE.findall(str(text or "").lower()) if w not in _STOPWORDS}


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _normalise(text: str) -> str:
    """Lowercase, and treat ``_``/``-``/space as the same separator."""
    return re.sub(r"[\s_\-]+", " ", str(text or "").lower())


#: Weight on a keyword found in the signal, relative to one in the threshold.
#: The signal is the observable; the threshold is a qualifier on it. Matching
#: them equally is how "massive balance sheet expansion" (threshold: "outpacing
#: real-sector energy throughput") got filed under grid-operator data.
_SIGNAL_WEIGHT = 2
_THRESHOLD_WEIGHT = 1


def _keyword_score(text: str, keywords: Sequence[str]) -> tuple[int, str | None]:
    """Total specificity of the keywords matching ``text``, and the best one.

    Matching is anchored at a word boundary but open at the end, so stems work
    ("regulat" catches regulatory/regulation) without a short keyword matching
    inside a longer word — the bug that filed "widespread deployment" under
    financial data because "spread" appeared inside "widespread".

    Score is the summed *length* of the matched keywords rather than their
    count, so a class matching on "clearinghouse" outranks one matching on
    "climate" in the same sentence. Specificity is the better tie-break.
    """
    if not text:
        return 0, None
    total = 0
    best: str | None = None
    for keyword in keywords:
        needle = _normalise(keyword).strip()
        if not needle:
            continue
        if re.search(r"\b" + re.escape(needle), text):
            total += len(needle)
            if best is None or len(needle) > len(best):
                best = needle
    return total, best


def _best_watcher(
    signal: str, threshold: str
) -> tuple[str, tuple[str, ...], str | None] | None:
    """The highest-scoring watcher class, or ``None`` if nothing matched."""
    signal_text = _normalise(signal)
    threshold_text = _normalise(threshold)
    ranked: list[tuple[int, int, str, tuple[str, ...], str | None]] = []
    for order, (series_class, keywords, examples) in enumerate(WATCHER_CLASSES):
        sig_score, sig_best = _keyword_score(signal_text, keywords)
        thr_score, thr_best = _keyword_score(threshold_text, keywords)
        score = sig_score * _SIGNAL_WEIGHT + thr_score * _THRESHOLD_WEIGHT
        if score:
            ranked.append((score, -order, series_class, examples, sig_best or thr_best))
    if not ranked:
        return None
    ranked.sort(key=lambda r: (-r[0], -r[1]))
    _, _, series_class, examples, matched = ranked[0]
    return series_class, examples, matched


def attribution_key(entry_id: str, index: int) -> str:
    return f"attr:{entry_id}#{index}"


def _record_cards(record: Mapping[str, Any]) -> list[str]:
    """Every card this record leans on — citations, target, formation parents."""
    ids: list[str] = []
    for value in record.get("cited_card_ids") or []:
        if isinstance(value, str):
            ids.append(value)
    target = record.get("target_card_id")
    if isinstance(target, str) and target:
        ids.append(target)
    for value in record.get("formed_on") or []:
        if isinstance(value, str) and not value.startswith("candidate:"):
            ids.append(value)
    return list(dict.fromkeys(ids))


def classify_condition(
    signal: str,
    threshold: str,
    record: Mapping[str, Any],
    corpus: AttributionCorpus,
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    """Return ``(binding, watcher)`` — exactly one of the two is populated.

    Tried in descending order of certainty: a literal corpus identifier, then an
    exact quantity name, then a tension kind carried by a card this record
    already cites, then a strong overlap against a recorded rupture signal.
    Anything that survives all four is genuinely external and gets a watcher.
    """
    haystack = f"{signal} {threshold}"
    normalised = _normalise(haystack)
    cards = _record_cards(record)

    # 1. A literal identifier, pasted into the signal or threshold field.
    for match in _TENSION_RE.findall(haystack):
        if match in corpus.tensions:
            tension = corpus.tensions[match]
            return (
                {
                    "kind": "tension",
                    "ref": match,
                    "detail": {
                        "tension_kind": tension["kind"],
                        "phase": tension["phase"],
                        "rupture_signal": tension["rupture_signal"],
                        "machines": tension["machines"][:6],
                    },
                    "method": "literal-id",
                    "why": (
                        "the condition names this tension id outright — the "
                        "corpus records it, with its own rupture signal"
                    ),
                },
                None,
            )
    for match in _CANDIDATE_RE.findall(haystack):
        return (
            {
                "kind": "candidate",
                "ref": match,
                "detail": {},
                "method": "literal-id",
                "why": (
                    "the condition waits on another sealed candidate in this "
                    "same ledger — a second-order dependency, not a prose "
                    "observable"
                ),
            },
            None,
        )
    for match in _CARD_RE.findall(haystack):
        if match in corpus.card_ids:
            return (
                {
                    "kind": "card",
                    "ref": match,
                    "detail": {"name": corpus.card_names.get(match, match)},
                    "method": "literal-id",
                    "why": (
                        "the condition names a card the corpus holds; its "
                        "snapshots and tensions are the series to watch"
                    ),
                },
                None,
            )

    # 2. An exact quantity name. Prefer a prime mover measured over a machine
    #    this record already leans on — that is a series with a trajectory, not
    #    just a recorded value.
    for variable, count in sorted(
        corpus.state_variables.items(), key=lambda kv: (-len(kv[0]), kv[0])
    ):
        if _normalise(variable) not in normalised:
            continue
        movers = corpus.mover_ids.get(variable, [])
        overlapping = [
            m for m in movers if corpus.mover_machines.get(m, set()) & set(cards)
        ]
        chosen = overlapping or movers
        if chosen:
            mover_id = sorted(chosen)[0]
            return (
                {
                    "kind": "prime_mover",
                    "ref": mover_id,
                    "detail": {
                        "variable": variable,
                        "snapshots": count,
                        "machines": sorted(corpus.mover_machines.get(mover_id, set()))[:6],
                        "on_this_record": bool(overlapping),
                    },
                    "method": "variable-name",
                    "why": (
                        f"the condition names {variable}, which the ledger "
                        f"tracks as a prime mover"
                        + (
                            " over a machine this record already leans on"
                            if overlapping
                            else ""
                        )
                    ),
                },
                None,
            )
        return (
            {
                "kind": "state_variable",
                "ref": variable,
                "detail": {
                    "snapshots": count,
                    "cards": sorted(corpus.variable_cards.get(variable, set()))[:6],
                },
                "method": "variable-name",
                "why": (
                    f"the condition names {variable}, a state variable the "
                    f"corpus records in {count} snapshot(s)"
                ),
            },
            None,
        )

    # 3. A tension *kind*, resolved against the cards this record stands on.
    for kind in TENSION_KINDS:
        if _normalise(kind) not in normalised:
            continue
        for card in cards:
            for tid in corpus.tensions_by_machine.get(card, []):
                tension = corpus.tensions[tid]
                if tension["kind"] != kind:
                    continue
                return (
                    {
                        "kind": "tension",
                        "ref": tid,
                        "detail": {
                            "tension_kind": kind,
                            "phase": tension["phase"],
                            "rupture_signal": tension["rupture_signal"],
                            "machines": tension["machines"][:6],
                        },
                        "method": "tension-kind",
                        "why": (
                            f"the condition names the {kind} tension kind, and "
                            f"the corpus records one of that kind against "
                            f"{card}, a card this record cites"
                        ),
                    },
                    None,
                )

    # 4. A paraphrase of a rupture signal the corpus already records.
    signal_tokens = _tokens(signal)
    best: tuple[float, str] | None = None
    for card in cards:
        for tid in corpus.tensions_by_machine.get(card, []):
            rupture = corpus.tensions[tid].get("rupture_signal")
            if not rupture:
                continue
            score = _jaccard(signal_tokens, _tokens(rupture))
            if score >= RUPTURE_OVERLAP_FLOOR and (best is None or score > best[0]):
                best = (score, tid)
    if best is not None:
        score, tid = best
        tension = corpus.tensions[tid]
        return (
            {
                "kind": "tension",
                "ref": tid,
                "detail": {
                    "tension_kind": tension["kind"],
                    "phase": tension["phase"],
                    "rupture_signal": tension["rupture_signal"],
                    "machines": tension["machines"][:6],
                    "overlap": round(score, 3),
                },
                "method": "rupture-signal-overlap",
                "why": (
                    f"the condition restates the rupture signal the corpus "
                    f"already records for {tid} (token overlap {score:.2f})"
                ),
            },
            None,
        )

    # 5. Genuinely external — name the series class that could watch it.
    best_class = _best_watcher(signal, threshold)
    if best_class is not None:
        series_class, examples, matched = best_class
        return (
            None,
            {
                "series_class": series_class,
                "examples": list(examples),
                "matched_on": matched,
                "why": (
                    "no corpus quantity covers this; the observable is "
                    f"external and would be watched by {series_class}"
                ),
            },
        )

    domain = str(record.get("domain") or "").strip().lower()
    series_class, examples = DOMAIN_FALLBACK.get(domain, DEFAULT_FALLBACK)
    return (
        None,
        {
            "series_class": series_class,
            "examples": list(examples),
            "matched_on": None,
            "why": (
                "no corpus quantity and no keyword match; the record's "
                + (f"domain ({domain}) " if domain else "kind ")
                + f"puts the nearest watching series in {series_class}"
            ),
        },
    )


# --------------------------------------------------------------------------- #
# Building the addendum                                                        #
# --------------------------------------------------------------------------- #


def build_attributions(
    records: Sequence[Mapping[str, Any]],
    corpus: AttributionCorpus,
    *,
    only_unvouched: bool = True,
) -> list[dict[str, Any]]:
    """One attribution row per condition that needs one.

    ``only_unvouched`` keeps the addendum to the conditions the Almanac printed
    as sourceless. Passing ``False`` attributes every condition, vouched ones
    included, which is useful for auditing but makes a much larger file.
    """
    generated_at = datetime.now(timezone.utc).isoformat()
    rows: list[dict[str, Any]] = []
    for record in records:
        if record.get("kind") not in ("emergence", "termination"):
            continue
        source = record.get("source") or {}
        for index, trigger in enumerate(record.get("triggers") or []):
            if only_unvouched and trigger.get("vouched_by"):
                continue
            signal = str(trigger.get("signal") or "")
            threshold = str(trigger.get("threshold") or "")
            binding, watcher = classify_condition(signal, threshold, record, corpus)
            rows.append(
                {
                    "attribution_id": attribution_key(record["entry_id"], index),
                    "entry_id": record["entry_id"],
                    "condition_index": index,
                    "signal": signal,
                    "threshold": threshold,
                    "was_vouched": bool(trigger.get("vouched_by")),
                    # (a) the source record, named — no orphaned prose
                    "source_record": {
                        "label": record.get("label"),
                        "kind": record.get("kind"),
                        "seq": record.get("seq"),
                        "entry_id": record["entry_id"],
                        "target_card_id": record.get("target_card_id"),
                        "domain": record.get("domain"),
                        "brief_id": source.get("brief_id"),
                        "sealed_at": record.get("sealed_at"),
                        "atlas_view": record.get("atlas_view"),
                    },
                    # (b) a corpus binding, or (c) a named external watcher
                    "binding": binding,
                    "watcher": watcher,
                    "generated_at": generated_at,
                }
            )
    return rows


def build_grounding_attributions(
    records: Sequence[Mapping[str, Any]],
    corpus: AttributionCorpus,
) -> list[dict[str, Any]]:
    """Attribute the records whose citations came back as bare ids.

    The prophecy head is asked to cite as ``[cite_machine:machine:<id>]``. A
    couple of records came back with the brackets dropped, so the verifier
    logged their grounding as ``bare_ids`` and the Almanac prints them in a
    weaker provenance style — which reads as *we do not know what this stands
    on*. That is not the situation: the ids are there and they resolve. This
    row says so explicitly, resolving each one against the corpus, so the
    weaker style is explained rather than left as a shadow on the record.
    """
    generated_at = datetime.now(timezone.utc).isoformat()
    rows: list[dict[str, Any]] = []
    for record in records:
        source = record.get("source") or {}
        if str(source.get("grounding")) != "bare_ids":
            continue
        cited = [c for c in _record_cards(record) if c in corpus.card_ids]
        unresolved = [c for c in _record_cards(record) if c not in corpus.card_ids]
        rows.append(
            {
                "attribution_id": f"attr:{record['entry_id']}#grounding",
                "entry_id": record["entry_id"],
                "condition_index": -1,
                "row_type": "grounding",
                "signal": "",
                "threshold": "",
                "was_vouched": False,
                "source_record": {
                    "label": record.get("label"),
                    "kind": record.get("kind"),
                    "seq": record.get("seq"),
                    "entry_id": record["entry_id"],
                    "target_card_id": record.get("target_card_id"),
                    "domain": record.get("domain"),
                    "brief_id": source.get("brief_id"),
                    "sealed_at": record.get("sealed_at"),
                    "atlas_view": record.get("atlas_view"),
                },
                "binding": {
                    "kind": "grounding",
                    "ref": record["entry_id"],
                    "detail": {
                        "resolved_cards": [
                            {"id": c, "name": corpus.card_names.get(c, c)} for c in cited
                        ],
                        "unresolved": unresolved,
                    },
                    "method": "bare-id-resolution",
                    "why": (
                        f"the head cited {len(cited) + len(unresolved)} id(s) without "
                        f"the [cite_machine:…] brackets, so the verifier logged the "
                        f"grounding as bare. {len(cited)} of them resolve to real "
                        f"cards; the record stands on the corpus, and only the "
                        f"citation form was loose"
                        + (f"; {len(unresolved)} did not resolve" if unresolved else "")
                    ),
                },
                "watcher": None,
                "generated_at": generated_at,
            }
        )
    return rows


def load_attributions(path: Path | str) -> dict[str, dict[str, Any]]:
    """Read the addendum, keyed by ``attribution_id``. Last write wins."""
    file = Path(path)
    if not file.exists():
        return {}
    rows: dict[str, dict[str, Any]] = {}
    for line in file.read_text().splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        row = json.loads(stripped)
        rows[str(row["attribution_id"])] = row
    return rows


def write_attributions(
    path: Path | str,
    rows: Iterable[Mapping[str, Any]],
) -> dict[str, int]:
    """Append rows whose keys are not present yet. Never rewrites a line.

    Append-only, like the registry it annotates — an attribution that has been
    published is not silently revised. Rows already on disk are left exactly as
    they are, and the return value says how many were skipped for that reason.
    """
    file = Path(path)
    file.parent.mkdir(parents=True, exist_ok=True)
    existing = load_attributions(file)
    fresh = [dict(r) for r in rows if str(r["attribution_id"]) not in existing]
    if fresh:
        with file.open("a", encoding="utf-8") as handle:
            for row in fresh:
                handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return {
        "appended": len(fresh),
        "already_present": len(existing),
        "total": len(existing) + len(fresh),
    }


def attribution_summary(rows: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Counts the Almanac prints: bound vs external-with-a-named-watcher."""
    bound_by_kind: dict[str, int] = {}
    bound_by_method: dict[str, int] = {}
    watchers: dict[str, int] = {}
    total = bound = external = 0
    for row in rows:
        total += 1
        binding = row.get("binding")
        if binding:
            bound += 1
            kind = str(binding.get("kind"))
            method = str(binding.get("method"))
            bound_by_kind[kind] = bound_by_kind.get(kind, 0) + 1
            bound_by_method[method] = bound_by_method.get(method, 0) + 1
        else:
            external += 1
            series = str((row.get("watcher") or {}).get("series_class"))
            watchers[series] = watchers.get(series, 0) + 1
    return {
        "total": total,
        "bound": bound,
        "external": external,
        "by_kind": dict(sorted(bound_by_kind.items(), key=lambda kv: -kv[1])),
        "by_method": dict(sorted(bound_by_method.items(), key=lambda kv: -kv[1])),
        "by_watcher": dict(sorted(watchers.items(), key=lambda kv: -kv[1])),
    }


# --------------------------------------------------------------------------- #
# CLI — ``uv run python -m prime_radiant.divergence.attribution``              #
# --------------------------------------------------------------------------- #


def main(argv: Sequence[str] | None = None) -> int:
    import argparse

    root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(
        prog="prime_radiant.divergence.attribution",
        description="Build the ledger's attribution addendum.",
    )
    parser.add_argument("--registry", default=str(default_registry_path()))
    parser.add_argument("--attributions", default=None)
    parser.add_argument(
        "--db", default=str(root / "data" / "08_reporting" / "prime_radiant.duckdb")
    )
    parser.add_argument(
        "--all-conditions",
        action="store_true",
        help="attribute vouched conditions too (audit mode; much larger file)",
    )
    args = parser.parse_args(argv)

    registry = Path(args.registry)
    out = Path(args.attributions) if args.attributions else default_attributions_path(registry)

    records = [
        json.loads(line)
        for line in registry.read_text().splitlines()
        if line.strip()
    ]
    corpus = load_attribution_corpus(args.db)

    rows = build_attributions(
        records, corpus, only_unvouched=not args.all_conditions
    ) + build_grounding_attributions(records, corpus)
    stats = write_attributions(out, rows)
    summary = attribution_summary(r for r in rows if r.get("row_type") != "grounding")

    print(f"{out}: {stats['appended']} appended, {stats['total']} total")
    print(
        f"conditions attributed: {summary['total']} "
        f"({summary['bound']} bound to corpus quantities, "
        f"{summary['external']} external with a named watcher)"
    )
    print("  by binding kind:", summary["by_kind"])
    print("  by method:", summary["by_method"])
    print("  watcher classes:")
    for series, count in summary["by_watcher"].items():
        print(f"    {count:4d}  {series}")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI
    raise SystemExit(main())
