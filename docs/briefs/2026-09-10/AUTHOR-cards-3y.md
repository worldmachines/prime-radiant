# Session 3.y — §1.7.i Criminal / shadow-economy, sub-batch 2 of 2 (4 cards)

**Purpose:** second and final §1.7.i sub-batch. Same pattern as `AUTHOR-cards-3x.md` (read it) and
the 3.w smoke test (`SMOKE-cards-3w.md`), minus the tooling report. The cards are the deliverable.
Runs AFTER 3.x has merged (main carries `italian-mafia-cosa-nostra-class`,
`yakuza-japanese-boryokudan-class`, `triads-hong-kong-chinese-class`,
`russian-bratva-organized-crime-1991`).

## Mode and cluster

MODE=AUTHOR. Cluster: **§1.7.i Criminal / shadow-economy** (`batch-3-plan.md` §1.7.i, line ~577).
Eight §1.7.i cards are already on disk — siblings, never re-authored: the four above plus
`hawala-islamic-financial-network-class` (MM), `offshore-tax-haven-cayman-bvi-class` (DM),
`medellin-cartel-pablo-escobar-1976` (DM), `sinaloa-cartel-narcotraffic-1989` (DM). Author exactly:

| id | era | note |
|---|---|---|
| `machine:russian-laundromat-money-laundering-2008` | DM | instance; the ~$20 bn Moldovan-court / Latvian-bank scheme 2010–2014; author FIRST — bratva, offshore and SWIFT are its neighbours |
| `machine:conti-ransomware-collective-2020` | DM | instance; ransomware-as-a-service; Russian-state-aligned; 2022 leaks; ended/re-branded 2022 — a **short-lived machine** (lifespan floor is now 1) |
| `machine:lazarus-group-north-korean-apt-class` | DM | class; DPRK state cyber; SWIFT heist 2016, WannaCry 2017, crypto theft; author AFTER conti (banner against it) |
| `machine:wildlife-trafficking-network-class` | DM | class; ivory / rhino horn / pangolin; author LAST; couples to conservation + fishing + customs machinery |

`DISTINCT FROM` banners required: laundromat vs `offshore-tax-haven-cayman-bvi-class` and
`hawala-islamic-financial-network-class`; conti vs lazarus (session siblings, both directions) and
`military-drone-and-cyber-2000`; lazarus vs conti and `russian-bratva-organized-crime-1991`;
wildlife vs `sinaloa-cartel-narcotraffic-1989` (smuggling-network form) and
`factory-fishing-fleet-class`. Add others the author finds nearer.

## Pre-flighted cross-era sibling targets (era from `parent_machine` on disk — trust these)

DM (`t_active_start–end`, all live unless stated): `swift-network-1973`,
`visa-mastercard-payment-rails` (1958–), `stripe-payments-infrastructure-2010`,
`plaid-financial-data-aggregator-2013`, `coinbase-crypto-exchange-2012`,
`central-bank-fiat-post-nixon-1971`, `offshore-tax-haven-cayman-bvi-class` (1961–),
`russian-bratva-organized-crime-1991`, `sinaloa-cartel-narcotraffic-1989`,
`medellin-cartel-pablo-escobar-1976` (1976–1993, DEAD), `military-drone-and-cyber-2000`,
`aws-cloud-infrastructure-2006`, `microsoft-azure-cloud-2010`, `cloudflare-internet-middleware-2010`,
`github-code-collaboration-2008`, `linux-open-source-ecosystem-1991`,
`icann-ietf-w3c-internet-governance-1998` (1986–), `eu-gdpr-regulatory-apparatus-2018`,
`meta-social-media-platform-2004`, `info-substrate-social-platform-1995`,
`conservation-ngo-1960`, `factory-fishing-fleet-class` (1953–), `congolese-cobalt-mining-class`
(2002–), `openai-foundation-model-lab-2015`, `place:dubai-2000-2020`, `place:hong-kong-1980-2020`,
`place:shanghai-1990-2020`, `place:new-york-city-2000`.
MM: `hawala-islamic-financial-network-class` (750–), `world-bank-imf-complex-1944`,
`bell-system-att-1876` (1876–1984, DEAD), `soviet-gosplan-1921` (1921–1991, DEAD),
`ussr-military-industrial-complex-1930`, `us-new-deal-admin-state-1933`,
`mm-22-progressive-era-trust-busting-1890`, `opium-bengal-china-trade-class` (1793–1917, DEAD),
`kingdom-of-kongo-1390` (1390–1665, DEAD), `italian-mafia-cosa-nostra-class`,
`yakuza-japanese-boryokudan-class`, `triads-hong-kong-chinese-class`.
LM: `linux-as-lm-heretic-instance-1991`, `open-source-ecosystem-class` (2000–),
`public-interest-internet-archive-class` (1996–), `civic-data-trust-class` (2018–),
`rewilding-project-network-class` (2000–), `bioregional-rewilding-2020`,
`extinction-rebellion-network-class` (2018–).
Verify any *other* target's era from its file, never from the date suffix. `ls data/01_raw/cards/`
before assuming absence. A family-(1) kind needs genuine co-liveness; a DEAD target above admits
only family-(2) kinds (inheritance / `structural_homology`) or DECLINED prose.

## How to run it

Exactly as `AUTHOR-cards-3x.md` §"How to run it": you ARE the Tier-1 supervisor in an
orchestrator-created worktree; `meta-supervisor-prompt.md` MODE=AUTHOR + **Live patches** verbatim
in every Sonnet dispatch; Sonnet authors via the Agent tool, `model: sonnet`, ≤2 concurrent, no
worktree isolation, absolute worktree path given; order laundromat + conti, then lazarus, then
wildlife; pin every citation with `scripts/snapshot_sources.py` (PDF + Wayback supported; report
PDFs from FATF / UNODC / TRAFFIC / Chainalysis are expected sources here — pin them by URL, and if a
URL is dead try `--wayback`); never invent an `oldid`, DOI or hash; `parasitic_extraction` only
where the newer machine extracts from the older and `relation_direction` says so, otherwise
DECLINED prose + STATUS note; `gate_cards.py --targets <ids>` pre-flight; full lightweight gate incl.
PROVENANCE PIN GATE, `bootstrap_aliases.py`, `test_ingest_e2e`, `gate_cards.py <ids>`,
`uvx pre-commit run --files ...`; full suite credentials-blanked before close-out (baseline: the
line recorded in `docs/HANDOFF_2026-09-10.md` for the 3.x merge — never lower); commit per card;
**no push, no merge**; `AGENT_STATE.md` per COMMON.md §3, deleted in the final commit; scratch
under your scratchpad `3y/`. Close-out: STATUS.md §1.7.i row → 12/12, PROGRESS.md 3.y row,
v0.2-surfaces additions.

## Report back

As in 3.x: branch + tip; per card pinned / unpinned-with-reason counts, couplings authored vs
declined with kinds, banners; gate + pre-commit + suite lines; surfaces logged; refusals and why.

## Hard constraints

Never modify `schema.py`, the guide, the prompts, `brief.md`, any `findings.md`, any script, or
any existing card. Never `uv add`. Briefs, prompts and agent messages are **not citable sources**.
