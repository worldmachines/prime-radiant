"""P1–P5 — the DM→LM hold-out predictions, as sealable ledger entries.

Plan §8: *"Register P1–P5 and the first prophecy slate immediately — registration
has no dependencies."* §3: *"WS3 registration (sealing P1–P5) should happen the
moment the first prophecies/predictions exist."*

What P1–P5 are
--------------
Not a placeholder. They are the five DM→LM hold-out items in
``research/07-foresight-methodology/cross-era-validation-scorecard/findings.md``
§3 (items 6–10, numbered P1–P5 in that file's §4 aggregation table), authored
2026-05-25 in Wave 7 and accepted in ``research/PROGRESS.md``. Each already
carries a question, resolution criteria, quantitative thresholds, a stated
probability, a Brier tolerance band and a resolution year — everything the
ledger asks for except a hash and a seal.

They are dated, not conditional, so :func:`~.register.apply_vault_rule` does not
apply (see :mod:`.register` on ``shape``): a Brier-scored prediction resolving in
2030 has no trigger set to be armed, and vaulting all five behind an arithmetic
zero would contradict both §8 and §15.4.

Fidelity rules followed here
----------------------------
The transcription is verbatim where it is a claim and explicit where it is not:

- ``text`` is the item's **Question** line as written.
- ``tolerance_bands`` restates the thresholds already inside the question and
  resolution criteria as machine-checkable rows; no threshold is invented.
- ``window`` is ``None``. The items predate §15.1 and state no counterfactual
  discriminator; the review pass will record ``no_discriminator_sealed`` rather
  than have one fabricated for them.
- ``corpus_manifest_hash`` is ``None`` — these predate the KG and were derived
  from research findings, not from a corpus DB state. The seal anchors what
  actually produced them instead: the SHA-256 of ``findings.md`` at seal time,
  in ``source``.
- ``cited_card_ids`` lists only ids that resolve to a card on disk **today**.
  Most names in the source belong to the Wave-7 research vocabulary and have no
  card; they are preserved verbatim in ``sidecar.seed_cards_as_written`` and
  flagged in ``sidecar.reconciliation_notes`` rather than being guessed into
  nearby card ids, which would quietly rewrite the prediction's provenance.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path
from typing import Any, Sequence

from .register import AlreadySealedError, LedgerEntry, SealedRecord, seal

#: Source of record, relative to the project root.
SOURCE_FILE = Path(
    "research/07-foresight-methodology/cross-era-validation-scorecard/findings.md"
)
SOURCE_SECTION = "§3 DM→LM Hold-Out Items (items 6–10 = P1–P5)"
SOURCE_AUTHORED = "2026-05-25"
SOURCE_WAVE = "Wave 7 — cross-era-validation-scorecard"

#: Verbatim items. ``lines`` is the 1-based inclusive range in SOURCE_FILE.
HOLDOUT_ITEMS: list[dict[str, Any]] = [
    {
        "item": "P1",
        "entry_id": "holdout:p1-open-inference-2030",
        "title": "Open-Source LLM / Capture-Resistant AI Inference",
        "lines": [100, 111],
        "review_date": "2030-12-31",
        "horizon_year": 2030,
        "probability": 0.40,
        "text": (
            "With what probability will open-weight self-sovereign AI inference "
            "infrastructure achieve >50% of global production AI inference "
            "traffic by 2030? [EXTRAP]"
        ),
        "resolution_criteria": [
            "LM Machine `machine:llm-open-inference-protocol-class` with "
            "`parent_machine=LM`, `motor=null`, `machine_type=incorporeal`, "
            "`capture_resistance_index` rising (Wave 0 LM), `cross_era_couplings` "
            "includes `coupling_kind=substrate_provision` from "
            "`hyperscaler-cloud-platform-class` AND "
            "`coupling_kind=adapted_inheritance` from "
            "`open-source-software-ecosystem-class`, `canon_flag=[EXTRAP]`, "
            "`confidence=0.40`."
        ],
        "tolerance_bands": [
            {
                "metric": "share_of_global_production_ai_inference_traffic",
                "relation": ">",
                "value": 0.5,
                "unit": "fraction",
            },
            {
                "metric": "brier_score",
                "relation": "<=",
                "value": 0.16,
                "note": "standard threshold (resolves ≤2032)",
            },
        ],
        "target_machine_id": "machine:llm-open-inference-protocol-class",
        "seed_cards_as_written": [
            "hyperscaler-cloud-platform-class (DM-Day)",
            "open-source-software-ecosystem-class (LM-Dawn Stub 1)",
        ],
        "cited_card_ids": [],
        "generators": {
            "heretic_finder": "YES",
            "bug_feature_inverter": "YES",
            "machine_space_adjacency": "PARTIAL (ω≈0.50 > θ=0.30)",
        },
        "generator_coherence": "3/3 generators agree HIGH direction",
        "reconciliation_notes": [
            "target machine id has no card on disk at seal time; nearest are "
            "machine:llm-inference-platform-class (DM-side platform, not the "
            "LM-Dawn open-inference machine) and machine:llm-public-good-coop-class",
            "neither seed card id resolves to a card on disk at seal time",
        ],
    },
    {
        "item": "P2",
        "entry_id": "holdout:p2-decentralized-identity-2032",
        "title": "Decentralized Identity Protocol",
        "lines": [115, 126],
        "review_date": "2032-12-31",
        "horizon_year": 2032,
        "probability": 0.30,
        "text": (
            "With what probability will W3C DIDs + Verifiable Credentials achieve "
            ">100M active credential-holding users by 2032? [EXTRAP]"
        ),
        "resolution_criteria": [
            "LM Machine `machine:decentralized-identity-protocol-class` with "
            "`parent_machine=LM`, `motor=null`, `machine_type=incorporeal`, "
            "`cross_era_couplings` includes `coupling_kind=hostile_inheritance` "
            "from `national-identity-registry-class` (`purification_index≈0.75`) "
            "AND `coupling_kind=substrate_provision` from "
            "`internet-infrastructure-class`, `capture_resistance_index > 0.15`, "
            "`canon_flag=[EXTRAP]`, `confidence=0.30`."
        ],
        "tolerance_bands": [
            {
                "metric": "active_credential_holding_users",
                "relation": ">",
                "value": 100_000_000,
            },
            {"metric": "capture_resistance_index", "relation": ">", "value": 0.15},
            {
                "metric": "brier_score",
                "relation": "<=",
                "value": 0.16,
                "note": "standard threshold (resolves ≤2032)",
            },
        ],
        "target_machine_id": "machine:decentralized-identity-protocol-class",
        "seed_cards_as_written": [
            "internet-infrastructure-class (DM-Day)",
            "national-identity-registry-class (MM-Dusk, zombie_persistence_index≈0.70)",
        ],
        "cited_card_ids": ["machine:decentralized-identity-protocol-class"],
        "generators": {
            "heretic_finder": "YES",
            "bug_feature_inverter": "YES",
            "machine_space_adjacency": "PARTIAL (ω≈0.45 > θ=0.30, weak)",
        },
        "generator_coherence": "3/3 generators agree MODERATE-HIGH direction",
        "reconciliation_notes": [
            "neither seed card id resolves to a card on disk at seal time",
        ],
    },
    {
        "item": "P3",
        "entry_id": "holdout:p3-rewilding-network-2040",
        "title": "Rewilding Project Network (reverse substrate_jump)",
        "lines": [130, 141],
        "review_date": "2040-12-31",
        "horizon_year": 2040,
        "probability": 0.25,
        "text": (
            "With what probability will rewilding networks constitute ≥5% of "
            "global land-use expenditure, superseding industrial agriculture in "
            "≥3 regions, by 2040? [EXTRAP]"
        ),
        "resolution_criteria": [
            "LM Machine `machine:rewilding-project-network-class` with "
            "`parent_machine=LM`, `motor=null`, "
            "`machine_type=corporeal+animate`, "
            "`transition_pathway=substrate_jump` (DM-Day incorporeal conservation "
            "knowledge → LM-Dawn corporeal+animate primary substrate — reverse "
            "substrate_jump), `rewilding_fraction > 0.10` (Wave 0 LM variable "
            "threshold), `cross_era_couplings` includes "
            "`coupling_kind=adapted_inheritance` from `conservation-science-class` "
            "AND `coupling_kind=zombie_dependency` from "
            "`nation-state-land-registry-class`, `canon_flag=[EXTRAP]`, "
            "`confidence=0.25`."
        ],
        "tolerance_bands": [
            {
                "metric": "share_of_global_land_use_expenditure",
                "relation": ">=",
                "value": 0.05,
                "unit": "fraction",
            },
            {
                "metric": "regions_superseding_industrial_agriculture",
                "relation": ">=",
                "value": 3,
            },
            {"metric": "rewilding_fraction", "relation": ">", "value": 0.10},
            {
                "metric": "brier_score",
                "relation": "<=",
                "value": 0.19,
                "note": (
                    "relaxed threshold — long-horizon calibration drift at 2040 "
                    "(findings.md §4; long-horizon-calibration.md)"
                ),
            },
        ],
        "target_machine_id": "machine:rewilding-project-network-class",
        "seed_cards_as_written": [
            "conservation-science-class (DM-Day)",
            "industrial-agriculture-class (MM-Day, world_machine_phase=dusk)",
        ],
        "cited_card_ids": ["machine:rewilding-project-network-class"],
        "generators": {
            "heretic_finder": "YES",
            "bug_feature_inverter": "YES",
            "machine_space_adjacency": "PARTIAL (ω≈0.35, marginal; under-predicts "
            "the reverse substrate_jump)",
        },
        "generator_coherence": "2/3 generators agree HIGH direction (adjacency weak)",
        "reconciliation_notes": [
            "neither seed card id resolves to a card on disk at seal time "
            "(nearest to conservation-science-class is machine:conservation-ngo-1960)",
        ],
    },
    {
        "item": "P4",
        "entry_id": "holdout:p4-mutual-aid-scale-2040",
        "title": "Mutual-Aid Network at Scale",
        "lines": [145, 156],
        "review_date": "2040-12-31",
        "horizon_year": 2040,
        "probability": 0.20,
        "text": (
            "With what probability will mutual-aid networks (reciprocal, "
            "non-hierarchical, >500K participants) emerge as a recognized "
            "structural alternative to state social services in ≥2 OECD countries "
            "by 2040? [EXTRAP]"
        ),
        "resolution_criteria": [
            "LM Machine `machine:mutual-aid-network-scale-class` with "
            "`parent_machine=LM`, `motor=null`, "
            "`capture_resistance_index > 0.20` (Wave 0), `cross_era_couplings` "
            "includes `coupling_kind=hostile_inheritance` from "
            "`nonprofit-regulatory-regime-class` (`purification_index > 0.70`; "
            "IRS 501(c)(3) incompatible with mutual-aid reciprocity) AND "
            "`coupling_kind=sublimation_coupling` to `charitable-sector-class`, "
            "`canon_flag=[EXTRAP]`, `confidence=0.20`."
        ],
        "tolerance_bands": [
            {"metric": "participants", "relation": ">", "value": 500_000},
            {"metric": "oecd_countries", "relation": ">=", "value": 2},
            {"metric": "capture_resistance_index", "relation": ">", "value": 0.20},
            {"metric": "purification_index", "relation": ">", "value": 0.70},
            {
                "metric": "brier_score",
                "relation": "<=",
                "value": 0.19,
                "note": (
                    "relaxed threshold — long-horizon calibration drift at 2040 "
                    "(findings.md §4)"
                ),
            },
        ],
        "target_machine_id": "machine:mutual-aid-network-scale-class",
        "seed_cards_as_written": [
            "social-platform-class (DM-Day, InfoSubstrate-SocialPlatform)",
            "nonprofit-regulatory-regime-class (MM-Dusk)",
        ],
        "cited_card_ids": ["machine:mutual-aid-network-scale-class"],
        "generators": {
            "heretic_finder": "PARTIAL (heretic density not yet high)",
            "bug_feature_inverter": "YES",
            "machine_space_adjacency": "PARTIAL (ω≈0.30, borderline)",
        },
        "generator_coherence": "2/3 generators agree MODERATE direction",
        "reconciliation_notes": [
            "neither seed card id resolves to a card on disk at seal time "
            "(nearest to social-platform-class is "
            "machine:info-substrate-social-platform-1995)",
        ],
    },
    {
        "item": "P5",
        "entry_id": "holdout:p5-permacomputing-commons-2032",
        "title": "Permacomputing Commons",
        "lines": [160, 171],
        "review_date": "2032-12-31",
        "horizon_year": 2032,
        "probability": 0.20,
        "text": (
            "With what probability will a permacomputing commons (low-energy, "
            "ecologically-constrained computing, <10W/user average) achieve >1M "
            "participants by 2032? [EXTRAP]"
        ),
        "resolution_criteria": [
            "LM Machine `machine:permacomputing-commons-class` with "
            "`parent_machine=LM`, `motor=null`, "
            "`machine_type=corporeal+incorporeal`, "
            "`liveness_temporal_coupling > 0.50` (Wave 0 LM [CANON-definition]), "
            "`cross_era_couplings` includes `coupling_kind=sublimation_coupling` "
            "to `hyperscaler-cloud-platform-class` (renders hyperscaler "
            "ecological-externality logic obsolete without conflict), "
            "`capture_resistance_index > 0.15`, `canon_flag=[EXTRAP]`, "
            "`confidence=0.20`."
        ],
        "tolerance_bands": [
            {"metric": "participants", "relation": ">", "value": 1_000_000},
            {
                "metric": "energy_per_user",
                "relation": "<",
                "value": 10,
                "unit": "watts (average)",
            },
            {"metric": "liveness_temporal_coupling", "relation": ">", "value": 0.50},
            {"metric": "capture_resistance_index", "relation": ">", "value": 0.15},
            {
                "metric": "brier_score",
                "relation": "<=",
                "value": 0.16,
                "note": "standard threshold (resolves ≤2032)",
            },
        ],
        "target_machine_id": "machine:permacomputing-commons-class",
        "seed_cards_as_written": [
            "hyperscaler-cloud-platform-class (DM-Day)",
            "open-source-software-ecosystem-class (LM-Dawn)",
        ],
        "cited_card_ids": [],
        "generators": {
            "heretic_finder": "YES",
            "bug_feature_inverter": "YES",
            "machine_space_adjacency": "NO (ω≈0.15 < θ=0.30 — peripheral trap; "
            "explicitly predicts NOT ADJACENT)",
        },
        "generator_coherence": (
            "2/3 generators agree HIGH direction; adjacency explicitly disagrees "
            "— flagged for autoresearch A/B test"
        ),
        "reconciliation_notes": [
            "target machine id has no card on disk at seal time; the nearest is "
            "machine:permacomputing-collective-class (different id)",
            "neither seed card id resolves to a card on disk at seal time",
        ],
    },
]

#: Shared header assertion for all five items (findings.md:96).
COMMON_INVARIANTS = (
    "parent_machine=LM, phase_in_parent=dawn, motor=null [CANON — Wave 0 open "
    "question 2], confidence<0.5 ⇒ [EXTRAP] per schema §12.1.7, ≥1 "
    "cross_era_couplings"
)


def source_path(root: Path | str | None = None) -> Path:
    from ..trunk import config as trunk_config

    base = Path(root) if root else trunk_config.project_root()
    return base / SOURCE_FILE


def source_digest(root: Path | str | None = None) -> str:
    """SHA-256 of the source findings file — the real anchor for these items.

    These predictions predate the KG, so there is no corpus manifest hash to
    pin. Pinning the bytes of the document they were transcribed from is the
    honest equivalent: it makes the transcription auditable.
    """
    path = source_path(root)
    if not path.is_file():
        raise FileNotFoundError(f"holdout source not found: {path}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_entries(root: Path | str | None = None) -> list[LedgerEntry]:
    """The five holdout items as sealable entries. Deterministic."""
    digest = source_digest(root)
    entries: list[LedgerEntry] = []
    for spec in HOLDOUT_ITEMS:
        entries.append(
            LedgerEntry(
                entry_id=spec["entry_id"],
                kind="prediction",
                text=spec["text"],
                head=None,
                register=None,
                grammar_id=None,
                # No corpus state produced these — see the module docstring.
                corpus_manifest_hash=None,
                shape="dated",
                trigger_conditions=[],
                tolerance_bands=list(spec["tolerance_bands"]),
                resolution_criteria=list(spec["resolution_criteria"]),
                window=None,
                probability=spec["probability"],
                horizon_year=spec["horizon_year"],
                review_date=spec["review_date"],
                cited_card_ids=list(spec["cited_card_ids"]),
                sidecar={
                    "item": spec["item"],
                    "title": spec["title"],
                    "direction": "DM→LM",
                    "canon_flag": "[EXTRAP]",
                    "common_invariants": COMMON_INVARIANTS,
                    "target_machine_id": spec["target_machine_id"],
                    "target_card_present": bool(spec["cited_card_ids"]),
                    "seed_cards_as_written": list(spec["seed_cards_as_written"]),
                    "generators": dict(spec["generators"]),
                    "generator_coherence": spec["generator_coherence"],
                    "brier_formula": f"BS = ({spec['probability']} - o)^2",
                    "reconciliation_notes": list(spec["reconciliation_notes"]),
                },
                source={
                    "kind": "research_findings",
                    "file": str(SOURCE_FILE),
                    "section": SOURCE_SECTION,
                    "lines": spec["lines"],
                    "sha256": digest,
                    "authored": SOURCE_AUTHORED,
                    "wave": SOURCE_WAVE,
                    "transcription": (
                        "text is the item's Question line verbatim; tolerance "
                        "bands restate thresholds already present in the question "
                        "and resolution criteria; nothing is inferred"
                    ),
                },
                notes=(
                    "Sealed under plan §8 'Register P1–P5 … immediately'. Dated "
                    "(Brier-scored) prediction: the §15.2 vault rule does not "
                    "apply. No counterfactual discriminator was stated in the "
                    "source, so review will record 'no_discriminator_sealed'."
                ),
            )
        )
    return entries


def seal_holdout(
    *,
    registry_path: Path | str | None = None,
    now: Any = None,
    root: Path | str | None = None,
    skip_existing: bool = True,
) -> list[SealedRecord]:
    """Seal P1–P5. Re-runnable: already-sealed items are skipped, not doubled."""
    sealed: list[SealedRecord] = []
    for entry in build_entries(root):
        try:
            sealed.append(seal(entry, registry_path=registry_path, now=now, root=root))
        except AlreadySealedError:
            if not skip_existing:
                raise
    return sealed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m prime_radiant.divergence.holdout",
        description=(
            "Seal the five DM→LM hold-out predictions P1–P5 into the Divergence "
            "Ledger (plan §8). Source: "
            f"{SOURCE_FILE} {SOURCE_SECTION}."
        ),
    )
    parser.add_argument("--registry", help="registry path")
    parser.add_argument("--now", help="ISO timestamp to seal at (default: now, UTC)")
    parser.add_argument(
        "--dry-run", action="store_true", help="print the entries; write nothing"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    from datetime import datetime

    args = build_parser().parse_args(argv)
    registry = Path(args.registry) if args.registry else None
    now = datetime.fromisoformat(args.now) if args.now else None

    if args.dry_run:
        for entry in build_entries():
            print(
                f"{entry.sidecar['item']}  {entry.entry_id}  "
                f"review={entry.review_date}  p={entry.probability}  "
                f"shape={entry.effective_shape()}"
            )
        print("\n(dry run — nothing written)", file=sys.stderr)
        return 0

    sealed = seal_holdout(registry_path=registry, now=now)
    if not sealed:
        print("all five holdout items were already sealed; nothing appended")
        return 0
    for record in sealed:
        print(
            f"sealed seq={record.seq} {record.entry_id} status={record.status} "
            f"review={record.review_date} content_hash={record.content_hash[:12]}…"
        )
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entrypoint
    raise SystemExit(main())


__all__ = [
    "COMMON_INVARIANTS",
    "HOLDOUT_ITEMS",
    "SOURCE_FILE",
    "SOURCE_SECTION",
    "build_entries",
    "main",
    "seal_holdout",
    "source_digest",
]
