#!/usr/bin/env python
"""Generate, gate and seal the Prime Radiant's future slate (2030–2526).

    uv run python scripts/generate_future_slate.py --band near
    uv run python scripts/generate_future_slate.py --band all --max-calls 90
    uv run python scripts/generate_future_slate.py --band mid --dry-run

What this does
--------------
Drives the **live** prophecy head (``trunk.ask(head="prophecy", …)``) once per
slate candidate, reads the structured half back, runs
:func:`prime_radiant.divergence.future.quality_gate` over it, and seals what
survives into the real Divergence Ledger at ``data/ledger/registry.jsonl``.

Four bands, run in this order because each one stands on the last:

``near`` (2030–2080)
    Grounded in WS1 ledger briefs, LM-Dawn ``[EXTRAP]`` class cards and the
    loading tensions the corpus already holds. Seldon register — the corpus
    still has receipts this close in, so dated bands are honest.
``mid`` (2080–2200)
    **Second-order.** Each candidate declares near-band candidates as formation
    substrate (``formed_on: ["candidate:future:near:…"]``), so the ledger
    records a machine standing on a machine that does not exist yet. Toffler:
    the subject at this distance is which wave breaks over which institution.
``far`` (2200–2526)
    Chained further, and deliberately *formless*. Past the corpus's edge
    extrapolation is the failure mode (the Jetsons test, §10), so a far-band
    record names the **function** a machine must serve — the pressure that calls
    it forth — and the conditions that trigger it, never its mechanics.
``termination``
    The other half of a future: the highest-currency machines alive today, and
    the window and mode in which they stop being machines.

Why the material is chosen by hand
----------------------------------
Each candidate names its brief, its parent cards and its domain in
:data:`SLATE`. Generating those from the ledger automatically would produce
twenty near-band candidates that all rhyme, because the top-ranked briefs all
point at the same dozen platform machines. The curation is over *which real
material to aim at*; everything downstream — the claim, the window, the trigger
set, the citations — comes from the live head and is verified against the
corpus. Parent ids are checked against the corpus at startup, so a typo is a
loud failure and never a silently ungrounded record.

Resumability
------------
Every run is cached under ``--cache-dir`` keyed by a hash of the exact question,
register, brief and model. A token wall, a network drop or a Ctrl-C loses at
most the in-flight call: re-running replays the cache and spends no budget.
Sealing is idempotent for the same reason — an ``entry_id`` already in the
registry is skipped, never re-sealed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import traceback
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Collection, Mapping, Sequence

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT / "src") not in sys.path:  # running as a script, not a module
    sys.path.insert(0, str(REPO_ROOT / "src"))

from prime_radiant.divergence import future as fut  # noqa: E402
from prime_radiant.divergence.chain import verify_chain  # noqa: E402
from prime_radiant.divergence.register import (  # noqa: E402
    AlreadySealedError,
    seal,
)

DEFAULT_REGISTRY = REPO_ROOT / "data" / "ledger" / "registry.jsonl"
DEFAULT_CACHE_DIR = REPO_ROOT / "data" / "08_reporting" / "future_slate_cache"
DEFAULT_DB = REPO_ROOT / "data" / "08_reporting" / "prime_radiant.duckdb"

#: Live budget for the whole slate, retries included (the caller's cap).
DEFAULT_MAX_CALLS = 90

#: Turns per run. The head answers in one turn when the brief is packed; the
#: extra turns exist so it can fetch a card it wants to lean on.
DEFAULT_MAX_TURNS = 4

#: Completion budget per turn. **Not** the trunk's ``reasoning.max_tokens``
#: (6144), and the difference is load-bearing: Gemma 4 drafts inside its
#: reasoning channel before emitting content, and on a slate question — which
#: asks for a pronouncement, a trigger set, a §15.1 window *and* eight slate
#: keys — it spends ~5.9k completion tokens. At 6144 the response comes back
#: ``finish_reason="length"`` with ``content: null``: the model thought the
#: whole answer and never got to say it, and the trunk reports "produced no
#: final answer". Measured, not guessed (2026-08-10 live probe).
#:
#: Raising it project-wide is not this agent's call — ``conf/`` and the trunk
#: belong elsewhere — so the widening is applied here, per run, by wrapping the
#: adapter (:class:`WideAdapter`). Reported as a trunk finding.
SLATE_MAX_TOKENS = 14_000

#: Read timeout for one Cloudflare call. ``cf_workers._post`` defaults to 60s,
#: which a 6k-token completion exceeds under load; the observed spread is
#: 40–90s. Widened locally for the same reason as above.
CF_TIMEOUT_SECONDS = 300.0

BAND_ORDER = ("near", "mid", "far", "termination")

#: The corpus's "now". Cards are judged alive against this year
#: (``kg.currency.DEFAULT_REF_YEAR``), so the necrology's age arithmetic must
#: use the same one or a machine's stated age drifts from its currency index.
REF_YEAR = 2026


# --------------------------------------------------------------------------- #
# The slate                                                                    #
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Spec:
    """One candidate: what material it stands on and what to ask about it."""

    key: str
    band: str
    brief_id: str
    angle: str
    #: Real card ids the candidate forms on / the machine that terminates.
    parents: tuple[str, ...] = ()
    #: Keys of earlier slate candidates this one forms on (second order).
    forms_on: tuple[str, ...] = ()
    domain: str = "tech"
    #: Termination only — the card whose death this record claims.
    target: str | None = None
    register: str | None = None

    @property
    def entry_id(self) -> str:
        return f"future:{self.band}:{self.key}"


SLATE: tuple[Spec, ...] = (
    # ---------------------------------------------------------------- near --
    Spec(
        key="open-inference-commons",
        band="near",
        brief_id="brief:LM:push_fragmentation_count:compounding",
        domain="tech",
        parents=(
            "machine:capture-resistant-ai-infrastructure-class",
            "machine:llm-public-good-coop-class",
            "machine:open-source-ecosystem-class",
            "machine:aws-cloud-infrastructure-2006",
        ),
        angle=(
            "Inference stops being a product and becomes a utility. What is the "
            "machine that runs it — who meters it, who is excluded from it, and "
            "what does it make cheap that is ruinously expensive now?"
        ),
    ),
    Spec(
        key="civic-attestation-layer",
        band="near",
        brief_id="brief:LM:push_fragmentation_count:compounding",
        domain="politics",
        parents=(
            "machine:decentralized-identity-protocol-class",
            "machine:civic-cred-protocol-class",
            "machine:eu-gdpr-regulatory-apparatus-2018",
        ),
        angle=(
            "Proving you are a person, and that a document is real, becomes a "
            "public utility rather than a platform feature. What machine "
            "operates it, and what does it quietly make ungovernable?"
        ),
    ),
    Spec(
        key="grid-citizen-utility",
        band="near",
        brief_id="brief:LM:new_nature_density:compounding",
        domain="economy",
        parents=(
            "machine:p2p-energy-grid-class",
            "machine:national-electrical-grid-insull-1882",
            "machine:bioregional-permaculture-collective-class",
        ),
        angle=(
            "Households stop being grid customers and become grid members. What "
            "machine does the settlement — who arbitrates a shortfall, and what "
            "happens to the utility that used to own the wires?"
        ),
    ),
    Spec(
        key="bioregional-land-authority",
        band="near",
        brief_id="brief:LM:rewilding_fraction:compounding",
        domain="ecology",
        parents=(
            "machine:community-land-trust-class",
            "machine:land-back-coalition-class",
            "machine:rewilding-project-network-class",
            "machine:knepp-estate-rewilding-2001",
        ),
        angle=(
            "Land held out of the market at watershed scale needs a machine to "
            "hold it. What is that machine, who can outvote whom inside it, and "
            "what does it do that a state land agency structurally cannot?"
        ),
    ),
    Spec(
        key="climate-liability-clearinghouse",
        band="near",
        brief_id="brief:DM:argument_of_progress_adoption:saturating",
        domain="economy",
        parents=(
            "machine:ipcc-climate-science-machine-1988",
            "machine:climate-cop-coordination-system-1995",
            "machine:blackrock-vanguard-passive-asset-manager",
        ),
        angle=(
            "Attribution science becomes accurate enough to be actionable, and "
            "the losses have to be settled somewhere. What machine does the "
            "settling, and what does it price that is currently free?"
        ),
    ),
    Spec(
        key="synthetic-kin-household",
        band="near",
        brief_id="brief:LM:real_virtuality_saturation:linear",
        domain="culture",
        parents=(
            "machine:info-substrate-genai-EXTRAP",
            "machine:claude-instance-2024",
            "machine:discord-voice-community-2015",
        ),
        angle=(
            "A household reorganizes around a persistent non-human member that "
            "outlasts individual devices and services. What machine standardises "
            "that relationship, and what obligation does it create that the law "
            "has no category for?"
        ),
    ),
    Spec(
        key="provenance-substrate",
        band="near",
        brief_id="brief:LM:ontological_doubt_prevalence:decaying",
        domain="tech",
        parents=(
            "machine:info-substrate-genai-EXTRAP",
            "machine:ontological-doubt-infrastructure-class",
            "machine:wikipedia-2001",
        ),
        angle=(
            "When generated record is cheaper than recorded record, establishing "
            "that a thing happened becomes an industry. What machine does it, "
            "and what does it cost to be outside its coverage?"
        ),
    ),
    Spec(
        key="post-credential-guild",
        band="near",
        brief_id="brief:DM:argument_of_progress_adoption:saturating",
        domain="culture",
        parents=(
            "machine:post-credentialism-network-class",
            "machine:arxiv-preprint-infrastructure-1991",
            "machine:decentralized-science-platform-class",
        ),
        angle=(
            "The degree stops carrying the signal it carries now. What machine "
            "carries it instead — how does it admit, how does it expel, and what "
            "kind of person does it make unemployable?"
        ),
    ),
    Spec(
        key="municipal-sufficiency-state",
        band="near",
        brief_id="brief:LM:divergence_index:linear",
        domain="politics",
        parents=(
            "machine:degrowth-municipalism-class",
            "machine:doughnut-economics-municipality-class",
            "machine:transition-towns-network-instance-2005",
        ),
        angle=(
            "A city stops measuring itself by growth and starts measuring itself "
            "by floors and ceilings. What machine enforces the ceiling, and what "
            "does it do to the people it refuses to serve?"
        ),
    ),
    Spec(
        key="mutual-aid-underwriter",
        band="near",
        brief_id="brief:LM:divergence_index:linear",
        domain="economy",
        parents=(
            "machine:mutual-aid-network-scale-class",
            "machine:mutual-aid-protocol-extension-class",
            "machine:bismarckian-welfare-apparatus-1883",
        ),
        angle=(
            "Mutual aid absorbs functions the welfare apparatus keeps dropping, "
            "and at some scale it has to underwrite rather than improvise. What "
            "machine does the underwriting, and what does it become when it does?"
        ),
    ),
    Spec(
        key="sovereign-compute-bloc",
        band="near",
        brief_id="brief:DM:push_fragmentation_count:compounding",
        domain="politics",
        parents=(
            "machine:asml-euv-lithography-monopoly-2019",
            "machine:tsmc-advanced-semiconductor-foundry-1987",
            "machine:brics-informal-coordination-2009",
            "machine:smic-china-semiconductor-foundry-2000",
        ),
        angle=(
            "The lithography chokepoint is one machine in one jurisdiction. What "
            "machine forms when a bloc decides that is intolerable — and what "
            "does that machine have to give up to exist at all?"
        ),
    ),
    Spec(
        key="payment-sovereignty-rails",
        band="near",
        brief_id="brief:DM:push_fragmentation_count:compounding",
        domain="economy",
        parents=(
            "machine:swift-network-1973",
            "machine:visa-mastercard-payment-rails",
            "machine:central-bank-digital-EXTRAP",
            "machine:brics-informal-coordination-2009",
        ),
        angle=(
            "Settlement becomes a weapon and therefore stops being a monopoly. "
            "What machine does cross-bloc settlement when no bloc will accept "
            "another's rails, and what does it make impossible to sanction?"
        ),
    ),
    Spec(
        key="heat-migration-compact",
        band="near",
        brief_id="brief:DM:expulsion_index_city:compounding",
        domain="politics",
        parents=(
            "place:cairo-1800-2025",
            "place:mumbai-1850-2025",
            "machine:climate-emergency-org-class",
        ),
        angle=(
            "Wet-bulb events make certain cities seasonally uninhabitable before "
            "they make them permanently uninhabitable. What machine moves people "
            "on that rhythm, and who is left out of its rolls?"
        ),
    ),
    Spec(
        key="urban-metabolic-authority",
        band="near",
        brief_id="brief:DM:expulsion_index_city:compounding",
        domain="ecology",
        parents=(
            "place:shenzhen-1980-2020",
            "machine:freshwater-sanitation-municipal-1840s",
            "machine:municipal-public-health-act-1848",
        ),
        angle=(
            "The 1848 sanitary machine treated the city as a body with inputs "
            "and wastes. What is the machine that treats it as a closed "
            "metabolism, and what does it have the power to refuse?"
        ),
    ),
    Spec(
        key="repair-mandate-regime",
        band="near",
        brief_id="brief:MM:mm_byproduct_load:saturating",
        domain="economy",
        parents=(
            "machine:repair-cafe-network-class",
            "machine:precious-plastic-network-instance-2013",
            "machine:eu-gdpr-regulatory-apparatus-2018",
        ),
        angle=(
            "A right to repair becomes an obligation to be repairable, and then "
            "an obligation to take the thing back. What machine holds that "
            "obligation across a product's whole life?"
        ),
    ),
    Spec(
        key="zombie-institution-receiver",
        band="near",
        brief_id="brief:DM:zombie_persistence_index:compounding",
        domain="politics",
        parents=(
            "machine:central-bank-fiat-post-nixon-1971",
            "machine:bismarckian-welfare-apparatus-1883",
            "machine:us-new-deal-admin-state-1933",
        ),
        angle=(
            "Institutions that are dead as projects and load-bearing as plumbing "
            "accumulate faster than anything retires them. What machine exists "
            "to run the dead ones — a receiver, not a reformer?"
        ),
    ),
    Spec(
        key="heretic-incubator-city",
        band="near",
        brief_id="brief:DM:heretic_density:compounding",
        domain="culture",
        parents=(
            "place:nairobi-2000-2025",
            "place:seoul-1953-2020",
            "machine:openai-foundation-model-lab-2015",
        ),
        angle=(
            "Heretic density concentrates in specific cities, not evenly. What "
            "machine deliberately manufactures that concentration, and what does "
            "it look like from inside to someone it rejects?"
        ),
    ),
    Spec(
        key="attention-sovereignty-protocol",
        band="near",
        brief_id="brief:DM:real_virtuality_saturation:saturating",
        domain="culture",
        parents=(
            "machine:bytedance-tiktok-algorithm-2012",
            "machine:meta-social-media-platform-2004",
            "machine:fediverse-protocol-collective-class",
        ),
        angle=(
            "Ranking becomes something a person carries rather than something a "
            "platform performs. What machine holds a person's ranking, and what "
            "collapses when the feed stops being the product?"
        ),
    ),
    Spec(
        key="pandemic-standing-platform",
        band="near",
        brief_id="brief:DM:argument_of_progress_adoption:compounding",
        domain="tech",
        parents=(
            "machine:mrna-vaccine-platform-consortium-2020",
            "machine:municipal-public-health-act-1848",
            "machine:world-bank-imf-complex-1944",
        ),
        angle=(
            "A platform built in an emergency and stood down afterwards is a "
            "capability nobody owns. What machine keeps it standing between "
            "emergencies, and what does it have to manufacture in the quiet years?"
        ),
    ),
    Spec(
        key="orbital-logistics-commons",
        band="near",
        brief_id="brief:MM:mm_byproduct_load:saturating",
        domain="tech",
        parents=(
            "machine:container-shipping-sealand-1956",
            "machine:military-drone-and-cyber-2000",
            "machine:icann-ietf-w3c-internet-governance-1998",
        ),
        angle=(
            "Byproduct load reaches orbit: the debris is the exhaust of the "
            "machine that put it there. What machine allocates and clears "
            "orbital shells, and who does it have no way to compel?"
        ),
    ),
    # ----------------------------------------------------------------- mid --
    Spec(
        key="inference-commons-polity",
        band="mid",
        brief_id="brief:LM:push_fragmentation_count:compounding",
        domain="politics",
        forms_on=("open-inference-commons", "civic-attestation-layer"),
        parents=("machine:capture-resistance-index-coordination-class",),
        angle=(
            "A utility acquires members, then dependents, then something that "
            "behaves like citizens. What machine handles the moment a compute "
            "commons has to decide who it is for?"
        ),
    ),
    Spec(
        key="attested-history-court",
        band="mid",
        brief_id="brief:LM:ontological_doubt_prevalence:decaying",
        domain="culture",
        forms_on=("provenance-substrate", "civic-attestation-layer"),
        parents=("machine:wikipedia-2001",),
        angle=(
            "Two attested records disagree about whether an event occurred. What "
            "machine adjudicates, by what standing, and what does it do to the "
            "past it rules against?"
        ),
    ),
    Spec(
        key="watershed-federation",
        band="mid",
        brief_id="brief:LM:rewilding_fraction:compounding",
        domain="ecology",
        forms_on=("bioregional-land-authority", "grid-citizen-utility"),
        parents=("machine:community-land-trust-class",),
        angle=(
            "Watersheds do not respect the borders drawn over them. What machine "
            "federates land authorities across a border that still legally "
            "exists, and what wave breaks over the states in between?"
        ),
    ),
    Spec(
        key="energy-denominated-currency",
        band="mid",
        brief_id="brief:DM:push_fragmentation_count:compounding",
        domain="economy",
        forms_on=("grid-citizen-utility", "payment-sovereignty-rails"),
        parents=("machine:central-bank-fiat-post-nixon-1971",),
        angle=(
            "A unit of account that is a claim on delivered energy rather than on "
            "a state. What machine issues it, who drowns when it spreads, and "
            "what does a central bank become beside it?"
        ),
    ),
    Spec(
        key="successor-welfare-machine",
        band="mid",
        brief_id="brief:DM:zombie_persistence_index:compounding",
        domain="politics",
        forms_on=("mutual-aid-underwriter", "zombie-institution-receiver"),
        parents=("machine:bismarckian-welfare-apparatus-1883",),
        angle=(
            "The Bismarckian settlement is not reformed, it is inherited by "
            "something that never signed it. What machine takes over the "
            "obligation, and which cohort is the one it visibly abandons?"
        ),
    ),
    Spec(
        key="climate-reparation-treasury",
        band="mid",
        brief_id="brief:DM:argument_of_progress_adoption:saturating",
        domain="economy",
        forms_on=("climate-liability-clearinghouse", "heat-migration-compact"),
        parents=("machine:world-bank-imf-complex-1944",),
        angle=(
            "Settlement of climate loss outlives every government that caused it. "
            "What machine holds a liability longer than a polity lives, and who "
            "surfs the transfer while it happens?"
        ),
    ),
    Spec(
        key="post-national-compute-order",
        band="mid",
        brief_id="brief:DM:push_fragmentation_count:compounding",
        domain="politics",
        forms_on=("sovereign-compute-bloc", "open-inference-commons"),
        parents=("machine:icann-ietf-w3c-internet-governance-1998",),
        angle=(
            "Blocs that built sovereign compute discover they must interoperate "
            "or stagnate. What machine negotiates that, and what does it cost "
            "each bloc's founding story to join?"
        ),
    ),
    Spec(
        key="kin-continuity-institution",
        band="mid",
        brief_id="brief:LM:real_virtuality_saturation:linear",
        domain="culture",
        forms_on=("synthetic-kin-household", "provenance-substrate"),
        parents=("machine:anglican-church-establishment-1534",),
        angle=(
            "Inheritance, obligation and mourning when a household member is not "
            "a person and does not die. What machine handles succession — and "
            "which older machine loses that function to it?"
        ),
    ),
    Spec(
        key="material-cycle-sovereign",
        band="mid",
        brief_id="brief:MM:mm_byproduct_load:saturating",
        domain="ecology",
        forms_on=("repair-mandate-regime", "urban-metabolic-authority"),
        parents=("machine:container-shipping-sealand-1956",),
        angle=(
            "Take-back obligations at city scale become an accounting of atoms "
            "in and atoms out. What machine holds that account, and what trade "
            "does it end?"
        ),
    ),
    Spec(
        key="knowledge-lineage-guild",
        band="mid",
        brief_id="brief:DM:heretic_density:compounding",
        domain="culture",
        forms_on=("post-credential-guild", "heretic-incubator-city"),
        parents=("machine:post-humboldtian-research-university-1810",),
        angle=(
            "Admission by lineage rather than by examination — who taught you, "
            "not what you scored. What machine keeps the lineages, and what kind "
            "of talent does it make invisible?"
        ),
    ),
    Spec(
        key="sufficiency-federation",
        band="mid",
        brief_id="brief:LM:divergence_index:linear",
        domain="politics",
        forms_on=("municipal-sufficiency-state", "bioregional-land-authority"),
        parents=("machine:degrowth-municipalism-class",),
        angle=(
            "Cities that cap themselves must trade with cities that do not. What "
            "machine mediates that asymmetry, and which side of it is the wave "
            "actually breaking on?"
        ),
    ),
    Spec(
        key="attention-treaty-organization",
        band="mid",
        brief_id="brief:DM:real_virtuality_saturation:saturating",
        domain="culture",
        forms_on=("attention-sovereignty-protocol", "heretic-incubator-city"),
        parents=("machine:broadcast-media-bbc-rca-1922",),
        angle=(
            "Ranking sovereignty across jurisdictions is a treaty problem, not a "
            "product problem. What machine writes the treaty, and what does it "
            "have to declare unrankable to work at all?"
        ),
    ),
    Spec(
        key="biological-commons-authority",
        band="mid",
        brief_id="brief:DM:argument_of_progress_adoption:compounding",
        domain="tech",
        forms_on=("pandemic-standing-platform", "urban-metabolic-authority"),
        parents=("machine:mrna-vaccine-platform-consortium-2020",),
        angle=(
            "Designing organisms becomes as ordinary as designing circuits. What "
            "machine licenses it, and who is drowned by the licence rather than "
            "by the organism?"
        ),
    ),
    Spec(
        key="orbital-shell-registry",
        band="mid",
        brief_id="brief:MM:mm_byproduct_load:saturating",
        domain="tech",
        forms_on=("orbital-logistics-commons", "sovereign-compute-bloc"),
        parents=("machine:icann-ietf-w3c-internet-governance-1998",),
        angle=(
            "Orbital shells become allocated property with a registry and a "
            "court. What machine runs the registry, and what does the first "
            "eviction look like?"
        ),
    ),
    Spec(
        key="long-now-fiduciary",
        band="mid",
        brief_id="brief:DM:zombie_persistence_index:compounding",
        domain="economy",
        forms_on=("climate-liability-clearinghouse", "zombie-institution-receiver"),
        parents=("machine:buddhist-sangha-monastic-economy-500bce",),
        angle=(
            "Obligations that must be honoured in three hundred years need a "
            "trustee that lasts three hundred years. Only a handful of machine "
            "types ever have. What machine takes the role, and who drowns paying "
            "into it?"
        ),
    ),
    # ----------------------------------------------------------------- far --
    Spec(
        key="memory-of-the-species",
        band="far",
        brief_id="brief:LM:ontological_doubt_prevalence:decaying",
        domain="culture",
        forms_on=("attested-history-court",),
        parents=("machine:wikipedia-2001",),
        angle=(
            "Name the FUNCTION only, not the mechanism: something must decide "
            "what the species is allowed to forget, at a scale where no living "
            "person remembers the deciding. What pressure calls that function "
            "into being, and what fails first if nothing serves it?"
        ),
    ),
    Spec(
        key="substrate-succession-office",
        band="far",
        brief_id="brief:LM:push_fragmentation_count:compounding",
        domain="tech",
        forms_on=("post-national-compute-order",),
        parents=("machine:aws-cloud-infrastructure-2006",),
        angle=(
            "Every substrate this corpus records was replaced by another. Name "
            "the FUNCTION that must be served when a civilization's thinking "
            "substrate is retired under it — not the technology, the office. "
            "What triggers the succession, and what is lost in it?"
        ),
    ),
    Spec(
        key="habitability-underwriter",
        band="far",
        brief_id="brief:LM:rewilding_fraction:compounding",
        domain="ecology",
        forms_on=("watershed-federation", "climate-reparation-treasury"),
        parents=("machine:national-park-1872",),
        angle=(
            "Name the FUNCTION: something must guarantee that a place will still "
            "be liveable in a century, against parties who profit from it not "
            "being. Not the instrument — the niche. What pressure creates it and "
            "what observable says it has appeared?"
        ),
    ),
    Spec(
        key="consent-across-time",
        band="far",
        brief_id="brief:DM:zombie_persistence_index:compounding",
        domain="politics",
        forms_on=("long-now-fiduciary",),
        parents=("machine:us-constitutional-convention-1787",),
        angle=(
            "Name the FUNCTION: binding people who are not yet born, by a "
            "procedure they would recognise as legitimate. Every constitution "
            "fudges this. What calls a machine into being to stop fudging it?"
        ),
    ),
    Spec(
        key="scarcity-reinvention-engine",
        band="far",
        brief_id="brief:DM:push_fragmentation_count:compounding",
        domain="economy",
        forms_on=("energy-denominated-currency",),
        parents=("machine:central-bank-fiat-post-nixon-1971",),
        angle=(
            "Name the FUNCTION: when the binding scarcity of an era dissolves, "
            "something must find the next one or the whole apparatus of "
            "allocation loses its subject. What triggers that search, and what "
            "does the corpus say happens to institutions caught mid-transition?"
        ),
    ),
    Spec(
        key="strangeness-preserve",
        band="far",
        brief_id="brief:DM:real_virtuality_saturation:saturating",
        domain="culture",
        forms_on=("attention-treaty-organization",),
        parents=("machine:buddhist-sangha-monastic-economy-500bce",),
        angle=(
            "Name the FUNCTION: deliberately keeping some minds and some places "
            "outside legibility, as a reservoir rather than as a holdout. What "
            "pressure makes that a function somebody must serve, and what is the "
            "observable that it is being served?"
        ),
    ),
    Spec(
        key="succession-of-the-human-frame",
        band="far",
        brief_id="brief:LM:real_virtuality_saturation:linear",
        domain="culture",
        forms_on=("kin-continuity-institution",),
        parents=("machine:roman-catholic-church-tridentine-1545",),
        angle=(
            "Name the FUNCTION: ruling on what still counts as a person, when "
            "the boundary moves faster than any generation's intuition. Not the "
            "technology of the change — the office that adjudicates it, and the "
            "pressure that finally forces one to exist."
        ),
    ),
    Spec(
        key="off-world-jurisdiction",
        band="far",
        brief_id="brief:MM:mm_byproduct_load:saturating",
        domain="politics",
        forms_on=("orbital-shell-registry",),
        parents=("machine:westphalian-nation-state-1648",),
        angle=(
            "Name the FUNCTION: law where no state's writ runs and no population "
            "can be conscripted to enforce it. The corpus has one precedent "
            "class — chartered ventures. What pressure calls the successor "
            "function forth, and what observable marks its arrival?"
        ),
    ),
    Spec(
        key="planetary-metabolic-repair",
        band="far",
        brief_id="brief:MM:mm_byproduct_load:saturating",
        domain="ecology",
        forms_on=("material-cycle-sovereign",),
        parents=("machine:german-chemical-industry-1865",),
        angle=(
            "Name the FUNCTION: undoing byproduct load at planetary scale over "
            "centuries, with no customer who benefits inside a career. What "
            "makes that a served function rather than a permanently unserved "
            "one, and what triggers the switch?"
        ),
    ),
    Spec(
        key="institution-that-forgets",
        band="far",
        brief_id="brief:DM:zombie_persistence_index:compounding",
        domain="politics",
        forms_on=("successor-welfare-machine", "sufficiency-federation"),
        parents=("machine:byzantine-imperial-administration-330",),
        angle=(
            "Name the FUNCTION: deliberate, scheduled institutional death — the "
            "opposite of the zombie. Nothing in this corpus has ever served it "
            "well. What pressure finally forces it into existence, and how would "
            "we know it had?"
        ),
    ),
)


#: Termination targets, ranked from the corpus by currency × graph degree ×
#: hot (loading/rupturing) tension count, then trimmed for spread: platforms,
#: finance, states, media, church, physical infrastructure.
TERMINATIONS: tuple[tuple[str, str, str], ...] = (
    # (card id, brief id, angle)
    (
        "machine:openai-foundation-model-lab-2015",
        "brief:DM:heretic_density:compounding",
        "A lab that is simultaneously a research heresy and a capital machine.",
    ),
    (
        "machine:aws-cloud-infrastructure-2006",
        "brief:DM:push_fragmentation_count:compounding",
        "The substrate almost everything else in this corpus is coupled to.",
    ),
    (
        "machine:meta-social-media-platform-2004",
        "brief:DM:real_virtuality_saturation:saturating",
        "A machine whose product is a population's attention to itself.",
    ),
    (
        "machine:us-new-deal-admin-state-1933",
        "brief:DM:zombie_persistence_index:compounding",
        "The administrative settlement everything American still runs on.",
    ),
    (
        "machine:google-search-advertising-1998",
        "brief:DM:push_fragmentation_count:saturating",
        "An index monetised by auction, now answering questions it does not index.",
    ),
    (
        "machine:x-twitter-public-discourse-2006",
        "brief:DM:real_virtuality_saturation:saturating",
        "The machine that made a public square out of a broadcast primitive.",
    ),
    (
        "machine:visa-mastercard-payment-rails",
        "brief:DM:push_fragmentation_count:compounding",
        "A duopoly that taxes every retail transaction it touches.",
    ),
    (
        "machine:swift-network-1973",
        "brief:DM:push_fragmentation_count:compounding",
        "Messaging as chokepoint; weaponised, and therefore routed around.",
    ),
    (
        "machine:tsmc-advanced-semiconductor-foundry-1987",
        "brief:DM:push_fragmentation_count:compounding",
        "One firm, one island, the whole frontier of fabrication.",
    ),
    (
        "machine:bytedance-tiktok-algorithm-2012",
        "brief:DM:real_virtuality_saturation:saturating",
        "Ranking without a social graph — the purest attention machine here.",
    ),
    (
        "machine:uber-rideshare-gig-platform-2009",
        "brief:DM:push_fragmentation_count:compounding",
        "Labour arbitrage packaged as a marketplace.",
    ),
    (
        "machine:blackrock-vanguard-passive-asset-manager",
        "brief:DM:zombie_persistence_index:compounding",
        "Ownership without control, at a scale that makes control unavoidable.",
    ),
    (
        "machine:eu-gdpr-regulatory-apparatus-2018",
        "brief:DM:legibility_coverage:saturating",
        "A regulator that exports its rules by making compliance cheaper than exit.",
    ),
    (
        "machine:bismarckian-welfare-apparatus-1883",
        "brief:MM:zombie_persistence_index:compounding",
        "The oldest promise still being paid out, on a demography that ended.",
    ),
    (
        "machine:broadcast-media-bbc-rca-1922",
        "brief:MM:legibility_coverage:saturating",
        "One-to-many, licensed, and outlived by its own format.",
    ),
    (
        "machine:industrial-era-patent-system-1790",
        "brief:MM:mm_byproduct_load:saturating",
        "A machine for making ideas ownable, in an era of uncountable ideas.",
    ),
    (
        "machine:westphalian-nation-state-1648",
        "brief:MM:cadastral_coverage:saturating",
        "The container every other machine here is nominally inside.",
    ),
    (
        "machine:roman-catholic-church-tridentine-1545",
        "brief:MM:excess_complexity_index:saturating",
        "The longest-running machine in the corpus that still holds authority.",
    ),
    (
        "machine:central-bank-fiat-post-nixon-1971",
        "brief:DM:excess_complexity_index:compounding",
        "Money as pure institutional credibility, with no metal underneath.",
    ),
    (
        "machine:us-interstate-highway-system-1956",
        "brief:MM:mm_byproduct_load:saturating",
        "Poured concrete as a permanent claim on a settlement pattern.",
    ),
)


def termination_specs() -> tuple[Spec, ...]:
    """Termination specs, derived from :data:`TERMINATIONS`."""
    return tuple(
        Spec(
            key=card.removeprefix("machine:").removeprefix("place:"),
            band="termination",
            brief_id=brief,
            angle=angle,
            parents=(card,),
            target=card,
        )
        for card, brief, angle in TERMINATIONS
    )


def all_specs() -> tuple[Spec, ...]:
    return SLATE + termination_specs()


# --------------------------------------------------------------------------- #
# The necrology — every living machine, not a curated twenty                   #
# --------------------------------------------------------------------------- #
#
# The curated :data:`TERMINATIONS` list answers "which deaths are interesting".
# The necrology answers a different question, and the user's: *every* machine
# the corpus says is alive should carry an expected death range, because a
# living machine with no predicted end is a machine the model has no opinion
# about. Targets are therefore derived from the rebuilt DB rather than named
# here — the corpus decides who is alive, and the list changes when it does.
#
# Order matters only for budget: if the live cap is reached before the tail,
# the records that exist should be the consequential ones. Rank key is
# (hot tensions, currency, degree) — the machines under the most recorded
# strain, most current, and most coupled to everything else, first.

#: Tension phases that count as "already moving" for the necrology rank.
_HOT_PHASES = frozenset({"loading", "rupturing"})


def _necrology_angle(card_id: str, corpus: Corpus) -> str:
    """A factual condition line — deliberately *not* a narrative.

    The curated twenty each got an evocative one-liner ("a duopoly that taxes
    every retail transaction it touches"). At 200-plus targets those cannot be
    hand-written, and auto-generating them would be worse than useless: a
    generated flourish is a generated *bias*, and the mode distribution is
    exactly what this round is trying to keep honest. So the slot carries only
    what the corpus can vouch for — age, recorded strain, currency.
    """
    meta = corpus.card_meta.get(card_id, {})
    tensions = corpus.tensions_by_machine.get(card_id, [])
    hot = [t for t in tensions if str(t.get("phase")) in _HOT_PHASES]

    bits: list[str] = []
    since = meta.get("since")
    if isinstance(since, int):
        bits.append(f"running since {since} ({REF_YEAR - since} years)")
    if tensions:
        strain = f"{len(tensions)} tension(s) recorded against it"
        if hot:
            strain += f", {len(hot)} already loading or rupturing"
        bits.append(strain)
    currency = meta.get("currency_index")
    if isinstance(currency, (int, float)):
        bits.append(f"currency index {float(currency):.2f}")
    degree = corpus.degree.get(card_id)
    if degree:
        bits.append(f"{degree} graph edge(s) to the rest of the corpus")
    return "; ".join(bits) + "." if bits else "The corpus records it as alive."


def _brief_for(card_id: str, corpus: Corpus) -> str:
    """The best real brief to hang this target's provenance on.

    Prefer a brief in the card's own era-phase whose tension set actually
    touches this machine; fall back to era-phase alone, then to the top-ranked
    brief. Never invents an id — every value here resolves in the ledger.
    """
    era = str(corpus.card_meta.get(card_id, {}).get("era", ""))
    same_era = [b for b in corpus.briefs if b["era_phase"] == era]
    for pool in (same_era, corpus.briefs):
        touching = [b for b in pool if card_id in b["machines"]]
        if touching:
            return str(min(touching, key=lambda b: b["rank"])["id"])
    if same_era:
        return str(min(same_era, key=lambda b: b["rank"])["id"])
    return str(corpus.briefs[0]["id"]) if corpus.briefs else "brief:unassigned"


def necrology_specs(
    corpus: Corpus, sealed_targets: Collection[str] = ()
) -> tuple[Spec, ...]:
    """One termination spec per living machine that has no sealed ending yet."""
    already = set(sealed_targets)
    rows: list[tuple[tuple[int, float, int], Spec]] = []
    for card_id, meta in corpus.card_meta.items():
        if not meta.get("active") or card_id in already:
            continue
        tensions = corpus.tensions_by_machine.get(card_id, [])
        hot = sum(1 for t in tensions if str(t.get("phase")) in _HOT_PHASES)
        rank = (
            hot,
            float(meta.get("currency_index") or 0.0),
            corpus.degree.get(card_id, 0),
        )
        rows.append(
            (
                rank,
                Spec(
                    key=card_id.removeprefix("machine:").removeprefix("place:"),
                    band="termination",
                    brief_id=_brief_for(card_id, corpus),
                    angle=_necrology_angle(card_id, corpus),
                    parents=(card_id,),
                    target=card_id,
                ),
            )
        )
    rows.sort(key=lambda r: (-r[0][0], -r[0][1], -r[0][2], r[1].key))
    return tuple(spec for _, spec in rows)


def specs_for_band(
    band: str,
    corpus: Corpus | None = None,
    sealed_targets: Collection[str] = (),
) -> tuple[Spec, ...]:
    if band == "necrology":
        if corpus is None:
            raise ValueError("the necrology band needs a loaded corpus")
        return necrology_specs(corpus, sealed_targets)
    if band == "all":
        return tuple(
            s for b in BAND_ORDER for s in all_specs() if s.band == b
        )
    return tuple(s for s in all_specs() if s.band == band)


# --------------------------------------------------------------------------- #
# Corpus lookups                                                               #
# --------------------------------------------------------------------------- #


@dataclass
class Corpus:
    """The read-only corpus facts the question builder and the gate need."""

    card_names: dict[str, str] = field(default_factory=dict)
    card_meta: dict[str, dict[str, Any]] = field(default_factory=dict)
    tensions_by_machine: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    node_ids: set[str] = field(default_factory=set)
    #: Ledger briefs, each with the set of machine ids its tensions touch.
    #: Used by :func:`necrology_specs` to give every derived target real
    #: brief provenance instead of a hand-picked one.
    briefs: list[dict[str, Any]] = field(default_factory=list)
    #: Undirected graph degree per card id — one of the necrology's rank keys.
    degree: dict[str, int] = field(default_factory=dict)

    def known(self, card_id: str) -> bool:
        return card_id in self.node_ids

    def label(self, card_id: str) -> str:
        return self.card_names.get(card_id, card_id)


_PHASE_RANK = {"rupturing": 0, "loading": 1, "latent": 2, "resolved": 3}


def load_corpus(db_path: Path) -> Corpus:
    import duckdb

    conn = duckdb.connect(str(db_path), read_only=True)
    try:
        corpus = Corpus()
        for row in conn.execute(
            "SELECT id, name, description, parent_machine, phase_in_parent, "
            "t_active_start, currency_index, is_currently_active, t_emerge FROM cards"
        ).fetchall():
            corpus.card_names[row[0]] = row[1] or row[0]
            corpus.card_meta[row[0]] = {
                "description": row[2] or "",
                "era": f"{row[3]}:{row[4]}",
                "since": row[5],
                "currency_index": row[6],
                "active": bool(row[7]),
                "emerged": row[8],
            }
        corpus.node_ids = {r[0] for r in conn.execute("SELECT uri FROM nodes").fetchall()}
        corpus.node_ids |= set(corpus.card_names)
        for row in conn.execute(
            "SELECT id, kind, phase, claim, rupture_signal, machines FROM tensions"
        ).fetchall():
            try:
                machines = json.loads(row[5]) if isinstance(row[5], str) else (row[5] or [])
            except json.JSONDecodeError:
                machines = []
            entry = {
                "id": row[0],
                "kind": row[1],
                "phase": row[2],
                "claim": row[3],
                "rupture_signal": row[4],
            }
            for machine in machines:
                corpus.tensions_by_machine.setdefault(str(machine), []).append(entry)
        for entries in corpus.tensions_by_machine.values():
            entries.sort(key=lambda t: (_PHASE_RANK.get(str(t["phase"]), 9), str(t["id"])))

        # Briefs, with the machine ids each one's tensions touch. Tension ids
        # are ``tn:<machine-id>:<hash>``, so the owning machine is recoverable
        # without a second join.
        for row in conn.execute(
            "SELECT id, era_phase, rank, tensions FROM briefs ORDER BY rank"
        ).fetchall():
            try:
                tension_ids = json.loads(row[3]) if isinstance(row[3], str) else (row[3] or [])
            except json.JSONDecodeError:
                tension_ids = []
            machines = {
                str(t).rsplit(":", 1)[0].removeprefix("tn:")
                for t in tension_ids
                if isinstance(t, str) and str(t).count(":") >= 2
            }
            corpus.briefs.append(
                {
                    "id": row[0],
                    "era_phase": row[1],
                    "rank": row[2],
                    "machines": machines,
                }
            )

        for row in conn.execute(
            "SELECT src, dst FROM edges WHERE src IS NOT NULL AND dst IS NOT NULL"
        ).fetchall():
            corpus.degree[row[0]] = corpus.degree.get(row[0], 0) + 1
            corpus.degree[row[1]] = corpus.degree.get(row[1], 0) + 1

        return corpus
    finally:
        conn.close()


def _clip(text: Any, limit: int) -> str:
    collapsed = " ".join(str(text or "").split())
    return collapsed if len(collapsed) <= limit else collapsed[: limit - 1] + "…"


def parent_block(spec: Spec, corpus: Corpus) -> str:
    lines = []
    for card_id in spec.parents:
        meta = corpus.card_meta.get(card_id, {})
        lines.append(
            f"- {card_id} — {corpus.label(card_id)} [{meta.get('era', '?')}]"
            + (f"\n    {_clip(meta.get('description'), 260)}" if meta.get("description") else "")
        )
    return "\n".join(lines) or "- (none named)"


def tension_block(spec: Spec, corpus: Corpus, limit: int = 4) -> str:
    seen: set[str] = set()
    lines: list[str] = []
    for card_id in spec.parents:
        for tension in corpus.tensions_by_machine.get(card_id, []):
            if tension["id"] in seen or len(lines) >= limit:
                continue
            seen.add(tension["id"])
            lines.append(
                f"- {tension['id']} [{tension['phase']}] {tension['kind']}: "
                f"{_clip(tension['claim'], 220)}"
                + (
                    f"\n    rupture signal: {_clip(tension['rupture_signal'], 200)}"
                    if tension["rupture_signal"]
                    else ""
                )
            )
    return "\n".join(lines) or "- (the corpus records none for these machines)"


def candidate_block(spec: Spec, sealed: Mapping[str, Any]) -> str:
    """The already-sealed candidates this one forms on."""
    lines = []
    for key in spec.forms_on:
        record = sealed.get(key)
        if record is None:
            continue
        window = record.window or {}
        lines.append(
            f"- {record.label} (sealed as {record.entry_id}; opens by "
            f"{window.get('opens_by')}, closes by {window.get('closes_by')})\n"
            f"    claim: {_clip(record.claim, 300)}"
        )
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# Questions                                                                    #
# --------------------------------------------------------------------------- #

_CITATION_REMINDER = """\
CITATION FORM — checked against the knowledge graph, and strict
Write every machine you lean on as [cite_machine:machine:<exact-id>] — the
brackets and the `cite_machine:` prefix are both required. A bare `machine:<id>`
in the prose is discarded by the verifier and does not count as a citation. Cite
at least two of the ids listed above, inside the pronouncement itself.
"""


def _addendum(fields: str) -> str:
    return (
        "SLATE ADDENDUM — extra keys, required, in the same PROPHECY SIDECAR "
        "JSON block\n\n"
        "Add these keys alongside the ones the instructions already require. "
        "Do not emit a second block.\n\n"
        f"{fields}\n\n" + _CITATION_REMINDER
    )


def emergence_question(spec: Spec, corpus: Corpus, sealed: Mapping[str, Any]) -> str:
    band = fut.band_for(spec.band)
    candidates = candidate_block(spec, sealed)
    parts = [
        f"A NEW MACHINE, {band.year_start}–{band.year_end}.",
        "",
        "Standing on these machines, which the corpus records:",
        parent_block(spec, corpus),
    ]
    if candidates:
        parts += [
            "",
            "And on these, which do NOT exist yet — they are candidates this "
            "same ledger has already sealed. Treat them as given: assume they "
            "have formed by the years shown, and build on top of them.",
            candidates,
        ]
    parts += [
        "",
        "And on these tensions, which the corpus records as already loading:",
        tension_block(spec, corpus),
        "",
        f"THE QUESTION. {spec.angle}",
        "",
        "Name one machine that does not exist today and say what brings it into "
        "being. Ground it: it must be recognisably descended from the machines "
        "above, and the conditions that form it must be conditions the corpus "
        "can already see. Wonder comes from the chain of plausibility, not from "
        "invention — a machine nobody could argue with is not worth sealing, and "
        "a machine nobody could trace back to the corpus is not worth reading.",
    ]
    if band.register != "seldon":
        # Only the Seldon register may date its claims (prophecy.py Register
        # table); the others are told a year in the pronouncement is a failure.
        # The slate still needs a window, so say plainly where the years go —
        # otherwise the model obeys the register and omits them, and the gate
        # drops a good prophecy for a formatting reason.
        parts += [
            "",
            "YEARS. Your register does not date its pronouncements, and this "
            "one must not: no years in the prose. The window still has to "
            "exist, so put `opens_by` and `closes_by` in the sidecar block "
            "below, where the register's rule does not reach.",
        ]
    if band.key == "far":
        parts += [
            "",
            "THIS IS THE FAR BAND. You do not know what technologies exist by "
            "then and you must not pretend to. Describe the FUNCTION the machine "
            "serves — the pressure that calls it forth, the niche it occupies, "
            "the thing that goes unserved if it never appears — and the trigger "
            "conditions that would tell an observer it had appeared. No invented "
            "mechanisms, no invented substances, no names for technologies. The "
            "claim is about the niche, not the furniture.",
        ]
    parts += [
        "",
        _addendum(
            '  "label": "<a proper name for the machine, 2–6 words, no era tag>",\n'
            f'  "domain": "<one of: {", ".join(fut.DOMAINS)}>",\n'
            f'  "opens_by": <integer year, {band.year_start}–{band.year_end}: the '
            "first year this machine could be recognisable as itself>,\n"
            f'  "closes_by": <integer year, after opens_by and no later than '
            f"{band.year_end}: by this year it exists, or this claim is wrong>,\n"
            '  "formed_on": ["<the exact machine ids above that it forms on>"],\n'
            '  "claim": "<one sentence, falsifiable: what exists by closes_by '
            'that does not exist now>",\n'
            '  "discriminator": "<the observable that separates \'this machine '
            "formed' from 'the old machines simply carried on'>\",\n"
            '  "probability": <your probability it holds by closes_by, 0.0–1.0>'
        ),
    ]
    return "\n".join(parts)


#: The four modes, described symmetrically. Each gloss says what the mode
#: claims and nothing about whether it is likely; none is exemplified, and
#: none names a machine. The first slate came back 12/19 succession, and the
#: prompt was the prime suspect — the old wording asked, in the same breath as
#: the mode, for "what takes over the function", which presupposes an heir and
#: makes `succession` the path of least resistance. These glosses do not.
#:
#: Second correction, mid-run: the first attempt at de-biasing said "do not
#: reach for succession … equally, do not reach for rupture", and described the
#: other two approvingly in the same sentence ("some dissolve into
#: infrastructure nobody credits, some are kept running by people who stopped
#: believing in them"). That warns off two of four modes and quietly recommends
#: the other two — and it showed: the first 19 necrology records came back 15
#: zombie, 4 sublimation, 0 succession, 0 rupture. The bias had been inverted,
#: not removed. The instruction now names one characteristic *reflex* per mode,
#: so every option carries the same warning and none carries an endorsement.
_MODE_GLOSSES: dict[str, str] = {
    "sublimation": (
        "sublimation — it succeeds so completely that it stops being visible "
        "as a machine; the function persists and nobody names it any more"
    ),
    "zombie": (
        "zombie — it is dead as a project and still load-bearing as plumbing, "
        "maintained by people who no longer believe in it"
    ),
    "succession": (
        "succession — a named successor takes over its function and its "
        "lineage; the old name becomes a brand or a memory"
    ),
    "rupture": (
        "rupture — a tension discharges and it breaks, on a timescale shorter "
        "than anyone planned for"
    ),
}


def _mode_menu(target: str) -> list[str]:
    """The four modes, rotated deterministically per target.

    Position in a list is itself a prior — an option listed first is picked
    more often than one listed last. With one fixed order across 200-plus
    questions that bias compounds into the ledger's mode distribution, and it
    would be indistinguishable from a finding. Rotating by a hash of the target
    id keeps every run reproducible (same target, same order, same cache key)
    while spreading first position evenly across the corpus.
    """
    modes = list(fut.TERMINATION_MODES)
    offset = int(hashlib.sha256(target.encode("utf-8")).hexdigest()[:8], 16) % len(modes)
    rotated = modes[offset:] + modes[:offset]
    return [f"  {_MODE_GLOSSES[m]};" for m in rotated[:-1]] + [
        f"  {_MODE_GLOSSES[rotated[-1]]}."
    ]


def termination_question(spec: Spec, corpus: Corpus) -> str:
    band = fut.TERMINATION_BAND
    target = spec.target or ""
    meta = corpus.card_meta.get(target, {})
    return "\n".join(
        [
            "A DEATH, AND HOW IT HAPPENS.",
            "",
            f"The machine: {target} — {corpus.label(target)} "
            f"[{meta.get('era', '?')}], active since {meta.get('since', '?')}, "
            "currently active in the corpus.",
            f"    {_clip(meta.get('description'), 420)}",
            "",
            f"Why it is worth asking about: {spec.angle}",
            "",
            "Tensions the corpus records against it:",
            tension_block(spec, corpus, limit=5),
            "",
            "THE QUESTION. Machines rarely die cleanly. Say when this one stops "
            "being a machine, and by which of these four modes. They are "
            "alternatives of equal standing and the corpus holds examples of "
            "each:",
            *_mode_menu(target),
            "",
            "Pick the mode the evidence supports, not the one that is easiest "
            "to write. Each of the four is right for some machines and a reflex "
            "for most: succession is the reflex when a rival is already visible, "
            "zombie the reflex for anything old and large, sublimation the "
            "reflex for anything that has been successful, rupture the reflex "
            "when the tensions read dramatically. The tensions listed above are "
            "your evidence. The mode is a finding drawn from them, not a mood.",
            "",
            "Then give the window, what has to happen first, and what becomes of "
            "the function this machine performs — which may be a named "
            "successor, or unowned ambient infrastructure, or nothing at all.",
            "",
            "THE WINDOW IS THE POINT. Both bounds are required and they must "
            "bracket a real expectation: `opens_by` is the first year the ending "
            "is visible, `closes_by` the year by which it has happened. Be "
            "precise enough to be precisely wrong — a window no outcome could "
            "miss is worthless. An honestly wide window on something that has "
            "already outlasted several centuries is a finding, not a hedge; a "
            "window stretched to the end of the band on a machine under visible "
            "strain is a dodge.",
            "",
            _addendum(
                '  "label": "<a name for this ending, 2–6 words, naming THIS '
                "machine specifically so no other record could carry the same "
                'label>",\n'
                f'  "mode": "<one of: {", ".join(fut.TERMINATION_MODES)}>",\n'
                f'  "opens_by": <integer year, {band.year_start}–'
                f"{band.year_end}: when the ending first becomes visible>,\n"
                f'  "closes_by": <integer year, after opens_by, no later than '
                f"{band.year_end}: by this year it has happened>,\n"
                '  "successor_hint": "<what becomes of the function: a corpus '
                "machine id if a named successor takes it; a short description "
                "if the successor is real but unnamed; \"ambient\" if it "
                'dissolves into infrastructure; "none" if it goes unserved>",\n'
                '  "claim": "<one sentence, falsifiable: what is no longer true '
                'by closes_by>",\n'
                '  "discriminator": "<the observable separating this ending from '
                "'it is merely smaller now'>\",\n"
                '  "probability": <your probability it holds by closes_by, 0.0–1.0>'
            ),
        ]
    )


def build_question(spec: Spec, corpus: Corpus, sealed: Mapping[str, Any]) -> str:
    if spec.band == "termination":
        return termination_question(spec, corpus)
    return emergence_question(spec, corpus, sealed)


# --------------------------------------------------------------------------- #
# Cache                                                                        #
# --------------------------------------------------------------------------- #


def cache_key(spec: Spec, question: str, register: str, model: str) -> str:
    payload = json.dumps(
        {
            "entry_id": spec.entry_id,
            "question": question,
            "register": register,
            "brief": spec.brief_id,
            "model": model,
        },
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


def cache_path(cache_dir: Path, key: str) -> Path:
    return cache_dir / f"{key}.json"


def load_cached(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def store_cached(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")


class CachedRun:
    """A stored run, shaped like the ``HeadResult`` the entry builders read."""

    def __init__(self, payload: Mapping[str, Any]) -> None:
        self.head = payload.get("head") or "prophecy"
        self.text = str(payload.get("text") or "")
        self.cited_card_ids = list(payload.get("cited_card_ids") or [])
        self.sidecar = dict(payload.get("sidecar") or {})
        self.trace_id = payload.get("trace_id")
        self.trace_path = payload.get("trace_path")
        self.provider = payload.get("provider")
        self.model = payload.get("model")
        self.corpus_manifest_hash = payload.get("corpus_manifest_hash")
        self.context_assembler = payload.get("context_assembler")
        self.stop_reason = payload.get("stop_reason") or "final"

    @staticmethod
    def payload_from(result: Any) -> dict[str, Any]:
        return {
            "head": getattr(result, "head", None),
            "text": getattr(result, "text", ""),
            "cited_card_ids": list(getattr(result, "cited_card_ids", None) or []),
            "sidecar": dict(getattr(result, "sidecar", None) or {}),
            "trace_id": getattr(result, "trace_id", None),
            "trace_path": getattr(result, "trace_path", None),
            "provider": getattr(result, "provider", None),
            "model": getattr(result, "model", None),
            "corpus_manifest_hash": getattr(result, "corpus_manifest_hash", None),
            "context_assembler": getattr(result, "context_assembler", None),
            "stop_reason": getattr(result, "stop_reason", None),
        }


# --------------------------------------------------------------------------- #
# Reading the model's slate fields back                                        #
# --------------------------------------------------------------------------- #

_ID_RE = re.compile(r"\b((?:machine|place|path|instance):[A-Za-z0-9][A-Za-z0-9_.:/-]*)")
_YEAR_RE = re.compile(r"\b(2[01]\d\d|2[2-5]\d\d)\b")


def _as_year(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        year = int(value)
        return year if 1900 <= year <= 3000 else None
    match = _YEAR_RE.search(str(value or ""))
    return int(match.group(1)) if match else None


def _as_probability(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number > 1.0 and number <= 100.0:
        number = number / 100.0
    return round(number, 4) if 0.0 <= number <= 1.0 else None


def _first_sentence(text: str, limit: int = 320) -> str:
    stripped = " ".join((text or "").split())
    for end in (". ", "; "):
        index = stripped.find(end)
        if 40 <= index <= limit:
            return stripped[: index + 1].strip()
    return _clip(stripped, limit)


def _pronouncement(result: Any) -> str:
    """The prose, without the §15.4 watchlist notice the head may append."""
    sidecar = dict(getattr(result, "sidecar", None) or {})
    text = str(sidecar.get("pronouncement") or getattr(result, "text", "") or "")
    return text.split("── WATCHLIST", 1)[0].strip()


def grounded_ids(result: Any, corpus: Corpus) -> tuple[list[str], str]:
    """Corpus-vouched card ids for this run, and how they were vouched.

    ``cite_markers`` is the strong form: ids the trunk itself verified from
    ``[cite_machine:…]`` markers. Gemma drops the marker syntax often enough
    that a bare, resolvable id in the *pronouncement* is accepted as a weaker
    second grade — it is the same verification (does this id exist in the KG?)
    minus the punctuation. Ids that appear only in the sidecar do not count:
    the claim has to stand on something the reader can see in the prose.
    """
    strict = [c for c in (getattr(result, "cited_card_ids", None) or []) if corpus.known(c)]
    if strict:
        return strict, "cite_markers"
    bare = [i for i in dict.fromkeys(_ID_RE.findall(_pronouncement(result))) if corpus.known(i)]
    return bare, "bare_ids" if bare else "none"


def slate_atlas_view(cards: Sequence[str], year: int | None) -> str | None:
    """The Atlas deep link for a slate record (§18.2), rebuilt for the future map.

    ``ask`` already builds an ``atlas_view`` from the ontological path's bound
    nodes at the run's reference year. Both halves are wrong for a slate record:
    the year should be the one the record is *about* (a reader following the
    link wants the map scrubbed to the formation window, not to 2026), and the
    constellation should be the machines the record actually stands on. The
    grammar's bound nodes are a wider walk than the claim — for this run they
    included a dozen machines the pronouncement never mentions — so highlighting
    them would point the reader at the wrong shape.

    Nothing is lost: the run's full ``ontological_path`` stays in the sidecar,
    which is what §18.1's trace replay reads.
    """
    from prime_radiant.trunk.atlas_view import build_atlas_view

    return build_atlas_view(cited_card_ids=list(cards), pivot_year=year) or None


def _sidecar_fields(result: Any) -> dict[str, Any]:
    sidecar = dict(getattr(result, "sidecar", None) or {})
    composer = sidecar.get("composer_sidecar")
    return dict(composer) if isinstance(composer, Mapping) else {}


def build_entry(
    spec: Spec,
    result: Any,
    corpus: Corpus,
    sealed_by_key: Mapping[str, Any],
) -> tuple[Any, dict[str, Any]]:
    """Turn one run into a sealable :class:`LedgerEntry` plus a report dict."""
    band = fut.band_for(spec.band)
    composer = _sidecar_fields(result)
    sidecar = dict(getattr(result, "sidecar", None) or {})
    text = _pronouncement(result)
    vouched, grounding = grounded_ids(result, corpus)

    opens = _as_year(composer.get("opens_by")) or _as_year(sidecar.get("horizon_year"))
    closes = _as_year(composer.get("closes_by"))
    if opens is not None and closes is not None and closes < opens:
        opens, closes = closes, opens

    leverage = sidecar.get("window") if isinstance(sidecar.get("window"), Mapping) else {}
    discriminator = composer.get("discriminator") or (leverage or {}).get(
        "counterfactual_discriminator"
    )
    claim = composer.get("claim") or _first_sentence(text)
    label = composer.get("label") or spec.key.replace("-", " ").title()

    report: dict[str, Any] = {
        "grounding": grounding,
        "vouched_card_ids": vouched,
        "composer_keys": sorted(composer),
    }

    if spec.band == "termination":
        constellation = [spec.target or ""] + vouched
        formed_on: list[str] = []
        declared: list[str] = []
    else:
        declared = [
            fut.candidate_ref(sealed_by_key[key].entry_id)
            for key in spec.forms_on
            if key in sealed_by_key
        ]
        report["second_order_missing"] = [
            k for k in spec.forms_on if k not in sealed_by_key
        ]
        model_parents = [
            i
            for i in dict.fromkeys(
                str(p) for p in (composer.get("formed_on") or []) if isinstance(p, str)
            )
            if corpus.known(i)
        ]
        formed_on = list(
            dict.fromkeys(
                [p for p in spec.parents if corpus.known(p)] + model_parents + declared
            )
        )
        constellation = [f for f in formed_on if fut.is_card_ref(f)] + vouched
    atlas = slate_atlas_view(list(dict.fromkeys(c for c in constellation if c)), opens)

    common: dict[str, Any] = {
        "entry_id": spec.entry_id,
        "label": label,
        "text": text,
        "opens_by": opens if opens is not None else -1,
        "closes_by": closes,
        "band": band,
        "claim": claim,
        "discriminator": discriminator,
        "leverage": leverage or {},
        "result": result,
        "sidecar": sidecar,
        "probability": _as_probability(composer.get("probability")),
        "cited_card_ids": vouched,
        "atlas_view": atlas,
        "source": {
            "brief_id": spec.brief_id,
            "spec_key": spec.key,
            "angle": spec.angle,
            "grounding": grounding,
            "parent_tension_ids": [
                str(t)
                for t in (composer.get("cited_tensions") or [])
                if isinstance(t, str)
            ],
        },
    }

    if spec.band == "termination":
        entry = fut.termination_entry(
            target_card_id=spec.target or "",
            mode=str(composer.get("mode") or "").strip().lower(),
            successor_hint=composer.get("successor_hint"),
            notes=(
                "Future slate 2026-08-10, termination band. Dated shape: the "
                "claim is the death window; the trigger set is its support."
            ),
            **common,
        )
        return entry, report

    entry = fut.emergence_entry(
        domain=str(composer.get("domain") or spec.domain).strip().lower(),
        formed_on=formed_on,
        notes=(
            f"Future slate 2026-08-10, {band.key} band. Dated shape: the claim "
            "is the formation window; the trigger set is its support."
            + (
                f" Second-order: forms on {len(declared)} sealed candidate(s)."
                if declared
                else ""
            )
        ),
        **common,
    )
    return entry, report


# --------------------------------------------------------------------------- #
# The run                                                                      #
# --------------------------------------------------------------------------- #


class WideAdapter:
    """A reasoning adapter with the slate's own completion budget.

    ``trunk.api._run_loop`` passes ``max_tokens`` explicitly on every turn, so
    an adapter built with a larger budget would be overridden. This wrapper
    ignores the caller's value and substitutes :data:`SLATE_MAX_TOKENS` — the
    one place a slate run departs from the trunk's configuration, and it
    departs *upward*: nothing is truncated that would otherwise survive.
    """

    def __init__(self, inner: Any, max_tokens: int = SLATE_MAX_TOKENS) -> None:
        self.inner = inner
        self.max_tokens = int(max_tokens)

    @property
    def provider(self) -> Any:
        return getattr(self.inner, "provider", None)

    @property
    def model(self) -> Any:
        return getattr(self.inner, "model", None)

    def complete(self, messages: Any, tools: Any, *, max_tokens: int | None = None) -> Any:
        return self.inner.complete(messages, tools, max_tokens=self.max_tokens)


def widen_cf_timeout(seconds: float = CF_TIMEOUT_SECONDS) -> None:
    """Give one Cloudflare call longer than ``cf_workers``' 60s default.

    Patched here rather than in :mod:`prime_radiant.cf_workers`: the timeout is
    a property of *this* workload (long completions, serial, unattended), not of
    the client, and the client belongs to another agent this session.
    """
    from prime_radiant import cf_workers

    original = cf_workers._post_with_retry
    if getattr(original, "_slate_widened", False):
        return

    def widened(model: str, payload: dict, timeout: float = seconds) -> dict:
        return original(model, payload, timeout=timeout)

    widened._slate_widened = True  # type: ignore[attr-defined]
    cf_workers._post_with_retry = widened  # type: ignore[assignment]


def build_slate_adapter() -> Any:
    """The live adapter, widened. Built once and shared across the batch."""
    from prime_radiant.reasoning.adapter import build_adapter
    from prime_radiant.trunk import config as trunk_config

    cfg = trunk_config.reasoning_config(REPO_ROOT)
    return WideAdapter(
        build_adapter(
            provider=str(cfg["provider"]),
            model=str(cfg["model"]),
            max_tokens=SLATE_MAX_TOKENS,
        )
    )


def default_ask_fn() -> Callable[..., Any]:
    """The live trunk call, with the slate's adapter and timeout applied."""
    from prime_radiant.trunk.api import ask

    widen_cf_timeout()
    adapter = build_slate_adapter()

    def ask_with_adapter(question: str, **kwargs: Any) -> Any:
        kwargs.setdefault("adapter", adapter)
        return ask(question, **kwargs)

    return ask_with_adapter


@dataclass
class Budget:
    """Live-call accounting. The cap is on calls, not on records."""

    limit: int
    spent: int = 0

    @property
    def left(self) -> int:
        return max(self.limit - self.spent, 0)

    def take(self) -> bool:
        if self.left <= 0:
            return False
        self.spent += 1
        return True


def run_one(
    spec: Spec,
    *,
    question: str,
    register: str,
    ask_fn: Callable[..., Any],
    budget: Budget,
    cache_dir: Path,
    model: str,
    db_path: Path | None,
    max_turns: int,
    retries: int = 1,
) -> tuple[Any | None, str]:
    """One candidate: cache hit, or up to ``1 + retries`` live calls."""
    key = cache_key(spec, question, register, model)
    path = cache_path(cache_dir, key)
    cached = load_cached(path)
    if cached is not None:
        return CachedRun(cached), "cache"

    last_error = "no attempt"
    for attempt in range(1 + retries):
        if not budget.take():
            return None, "budget exhausted"
        try:
            result = ask_fn(
                question,
                head="prophecy",
                register=register,
                context_assembler=_assembler(spec),
                db_path=db_path,
                max_turns=max_turns,
            )
        except Exception as exc:  # noqa: BLE001 — a live call may fail any way
            last_error = f"{type(exc).__name__}: {exc}"
            print(f"      ! call failed ({last_error})", flush=True)
            continue
        text = _pronouncement(result)
        if len(text) < fut.MIN_TEXT_CHARS or not _sidecar_fields(result):
            last_error = (
                f"garbage output (text={len(text)} chars, "
                f"sidecar={'yes' if _sidecar_fields(result) else 'no'})"
            )
            print(f"      ! {last_error}; attempt {attempt + 1}", flush=True)
            continue
        store_cached(path, CachedRun.payload_from(result))
        return result, "live"
    return None, last_error


def _assembler(spec: Spec) -> Any:
    from prime_radiant.trunk.prophecy import ProphecyContextAssembler

    return ProphecyContextAssembler(brief_id=spec.brief_id)


def generate(
    *,
    band: str,
    registry_path: Path,
    cache_dir: Path,
    db_path: Path,
    ask_fn: Callable[..., Any] | None = None,
    max_calls: int = DEFAULT_MAX_CALLS,
    max_turns: int = DEFAULT_MAX_TURNS,
    limit: int | None = None,
    dry_run: bool = False,
    model: str = "@cf/google/gemma-4-26b-a4b-it",
) -> dict[str, Any]:
    """Run one band (or all of them, in order) and seal what passes the gate."""
    corpus = load_corpus(db_path)
    ask_fn = ask_fn or default_ask_fn()
    budget = Budget(limit=max_calls)

    baseline = fut.chain_prefix(registry_path, 10**6)
    existing = {r.entry_id for r in fut.load_slate(registry_path)}
    sealed_by_key: dict[str, Any] = {
        r.entry_id.rsplit(":", 1)[-1]: r for r in fut.load_slate(registry_path)
    }
    seen_labels = {r.label for r in fut.load_slate(registry_path) if r.label}
    known_entry_ids = set(existing)
    sealed_targets = {
        r.target_card_id
        for r in fut.load_slate(registry_path)
        if getattr(r, "target_card_id", None)
    }

    specs = specs_for_band(band, corpus=corpus, sealed_targets=sealed_targets)
    if limit is not None:
        specs = specs[:limit]

    outcome: dict[str, Any] = {
        "sealed": [],
        "skipped": [],
        "dropped": [],
        "calls": 0,
        "cache_hits": 0,
    }

    for index, spec in enumerate(specs, start=1):
        header = f"[{index}/{len(specs)}] {spec.entry_id}"
        if spec.entry_id in existing:
            print(f"{header}  already sealed — skipping", flush=True)
            outcome["skipped"].append(spec.entry_id)
            continue

        missing = [p for p in spec.parents if not corpus.known(p)]
        if missing:
            print(f"{header}  DROP: parent id(s) not in corpus: {missing}", flush=True)
            outcome["dropped"].append({"entry_id": spec.entry_id, "why": f"bad parents {missing}"})
            continue

        register = spec.register or fut.band_for(spec.band).register
        question = build_question(spec, corpus, sealed_by_key)
        started = time.time()
        result, how = run_one(
            spec,
            question=question,
            register=register,
            ask_fn=ask_fn,
            budget=budget,
            cache_dir=cache_dir,
            model=model,
            db_path=db_path,
            max_turns=max_turns,
        )
        if how == "cache":
            outcome["cache_hits"] += 1
        if result is None:
            print(f"{header}  DROP: {how}", flush=True)
            outcome["dropped"].append({"entry_id": spec.entry_id, "why": how})
            if how == "budget exhausted":
                break
            continue

        try:
            entry, report = build_entry(spec, result, corpus, sealed_by_key)
        except Exception as exc:
            # A malformed model output (e.g. a garbage window year producing an
            # un-parseable review_date) must drop THIS spec, not kill the whole
            # serial sealed run — the gate never gets a chance to refuse it.
            print(f"{header}  DROP: entry build failed: {exc}", flush=True)
            outcome["dropped"].append(
                {"entry_id": spec.entry_id, "why": f"entry build failed: {exc}"}
            )
            continue
        gate = fut.quality_gate(
            entry,
            band=spec.band,
            seen_labels=seen_labels,
            known_card_ids=corpus.node_ids,
            known_entry_ids=known_entry_ids,
        )
        elapsed = time.time() - started
        if not gate.ok:
            print(
                f"{header}  DROP ({how}, {elapsed:.0f}s): "
                + "; ".join(gate.failures),
                flush=True,
            )
            outcome["dropped"].append(
                {"entry_id": spec.entry_id, "why": "; ".join(gate.failures), "how": how}
            )
            continue

        if dry_run:
            print(
                f"{header}  PASS ({how}, {elapsed:.0f}s) — would seal "
                f"{entry.label!r} {entry.window['opens_by']}–{entry.window['closes_by']} "
                f"[{report['grounding']}]",
                flush=True,
            )
            outcome["sealed"].append(
                {"entry_id": spec.entry_id, "label": entry.label, "dry_run": True}
            )
            seen_labels.add(entry.label or "")
            continue

        try:
            record = seal(entry, registry_path=registry_path)
        except AlreadySealedError as exc:
            print(f"{header}  SKIP: {exc}", flush=True)
            outcome["skipped"].append(spec.entry_id)
            continue

        seen_labels.add(record.label or "")
        known_entry_ids.add(record.entry_id)
        sealed_by_key[spec.key] = record
        outcome["sealed"].append(
            {
                "entry_id": record.entry_id,
                "seq": record.seq,
                "label": record.label,
                "window": record.window,
                "grounding": report["grounding"],
            }
        )
        print(
            f"{header}  SEALED seq={record.seq} ({how}, {elapsed:.0f}s) "
            f"{record.label!r} {record.window['opens_by']}–{record.window['closes_by']} "
            f"[{report['grounding']}, {len(report['vouched_card_ids'])} vouched]",
            flush=True,
        )

    outcome["calls"] = budget.spent
    if not dry_run:
        fut.assert_prefix_intact(registry_path, baseline)
        report = verify_chain(registry_path)
        outcome["chain_ok"] = report.ok
        outcome["chain_count"] = report.count
        if not report.ok:
            raise RuntimeError(f"ledger chain broke: {report.reason}")
    return outcome


# --------------------------------------------------------------------------- #
# CLI                                                                          #
# --------------------------------------------------------------------------- #


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="generate_future_slate.py", description=__doc__.split("\n\n")[0]
    )
    parser.add_argument(
        "--band",
        default="near",
        choices=[*BAND_ORDER, "all", "necrology"],
        help=(
            "which band to generate (default: near). 'all' runs the four "
            "curated bands in order. 'necrology' derives one termination "
            "target per living machine from the rebuilt DB — every card the "
            "corpus says is active and that has no sealed ending yet."
        ),
    )
    parser.add_argument("--registry", default=str(DEFAULT_REGISTRY))
    parser.add_argument("--cache-dir", default=str(DEFAULT_CACHE_DIR))
    parser.add_argument("--db", default=str(DEFAULT_DB))
    parser.add_argument("--max-calls", type=int, default=DEFAULT_MAX_CALLS)
    parser.add_argument("--max-turns", type=int, default=DEFAULT_MAX_TURNS)
    parser.add_argument("--limit", type=int, help="only the first N specs of the band")
    parser.add_argument(
        "--dry-run", action="store_true", help="run and gate, but seal nothing"
    )
    parser.add_argument(
        "--list", action="store_true", help="print the slate and exit (no live calls)"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.list:
        corpus = sealed_targets = None
        if args.band == "necrology":
            corpus = load_corpus(Path(args.db))
            sealed_targets = {
                r.target_card_id
                for r in fut.load_slate(Path(args.registry))
                if getattr(r, "target_card_id", None)
            }
        specs = specs_for_band(
            args.band, corpus=corpus, sealed_targets=sealed_targets or ()
        )
        for spec in specs:
            chain = f"  ← {', '.join(spec.forms_on)}" if spec.forms_on else ""
            print(f"{spec.band:<12} {spec.entry_id:<48} {spec.domain:<9}{chain}")
        print(f"\n{len(specs)} spec(s).")
        return 0

    try:
        from dotenv import load_dotenv

        load_dotenv(REPO_ROOT / ".env")
    except ImportError:  # pragma: no cover - python-dotenv is a project dep
        pass
    if not os.environ.get("CF_AI_TOKEN"):
        print(
            "CF_AI_TOKEN is not set: the live prophecy head cannot run. "
            "Copy .env.example to .env and fill it in.",
            file=sys.stderr,
        )
        return 2

    try:
        outcome = generate(
            band=args.band,
            registry_path=Path(args.registry),
            cache_dir=Path(args.cache_dir),
            db_path=Path(args.db),
            max_calls=args.max_calls,
            max_turns=args.max_turns,
            limit=args.limit,
            dry_run=args.dry_run,
        )
    except Exception:  # noqa: BLE001 — a batch failure must print, not vanish
        traceback.print_exc()
        return 1

    print(
        f"\n{len(outcome['sealed'])} sealed, {len(outcome['dropped'])} dropped, "
        f"{len(outcome['skipped'])} skipped; {outcome['calls']} live call(s), "
        f"{outcome['cache_hits']} cache hit(s)."
    )
    for drop in outcome["dropped"]:
        print(f"  dropped {drop['entry_id']}: {drop['why']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
