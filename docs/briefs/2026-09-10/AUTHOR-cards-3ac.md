# Session 3.ac — §1.7.j Subaltern / resistance / liberation, sub-batch 4 of 5 (4 cards)

**Purpose:** fourth §1.7.j sub-batch ("Feminist / LGBT / disability"). Same pattern as
`AUTHOR-cards-3x.md` / `AUTHOR-cards-3ab.md` (read both), minus the tooling report. Runs AFTER 3.ab
has merged.

## Mode and cluster

MODE=AUTHOR. Cluster: **§1.7.j** (`batch-3-plan.md` §1.7.j, "Feminist / LGBT / disability (4)").
Author exactly, in this order (first pair concurrent, then the second pair):

| id | era | note |
|---|---|---|
| `machine:wspu-suffragettes-uk-1903` | MM | instance; 1903–1917 (dissolved; short-lived, militant); banner vs `naacp-civil-rights-1909` (militancy vs litigation) and vs `sncc-snic-1960` |
| `machine:stonewall-act-up-lgbt-1969` | DM | instance-of-lineage; Stonewall 1969 → ACT UP 1987 as one rights-infrastructure machine (say so; ACT UP in `notable_instances`); banner vs `gay-marriage-legalization-2015-class` (movement vs legal outcome) |
| `machine:ada-uncrpd-disability-rights-1990` | DM | instance; ADA 1990 + UNCRPD 2006 as one legal-frame machine; banner vs `un-drips-indigenous-2007` (declaration vs enforceable statute) and vs `eu-gdpr-regulatory-apparatus-2018` |
| `machine:ni-una-menos-argentina-2015` | LM | instance; 2015–live; network-form feminist coordination, spread across Latin America; **LM card: every field needs an EXTRAP component**; banner vs WSPU (network vs organisation, a century apart — likely `structural_homology`) and vs `african-feminist-collective-class`; author LAST |

## Pre-flighted cross-era sibling targets (era from `parent_machine` on disk — trust these)

MM (`t_active_start–end`): `naacp-civil-rights-1909`, `sncc-snic-1960` (DEAD ~1970),
`black-panther-party-1966` (DEAD 1982), `american-indian-movement-aim-1968` (all on disk after 3.aa/3.ab),
`mm-25-trade-union-act-1871` (1871–), `bismarckian-welfare-apparatus-1883` (1883–),
`municipal-public-health-act-1848` (1848–), `statistical-public-health-farr-1840` (1839–),
`nhs-uk-national-health-service-1948` (1948–), `hindu-marriage-act-india-1955` (1955–),
`london-times-1785` (1785–), `info-substrate-newspaper-broadcast-1830` (1830–),
`broadcast-media-bbc-rca-1922` (1922–), `socialist-international-second-1889` (1889–1914),
`us-constitutional-convention-1787` (1787–), `us-new-deal-admin-state-1933` (1933–),
`anglican-church-establishment-1534` (1534–), `place:london-1900` (MM 1815–1914).
DM: `gay-marriage-legalization-2015-class` (2001–), `eu-gdpr-regulatory-apparatus-2018`,
`un-drips-indigenous-2007` (after 3.ab), `bismarckian-pflegeversicherung-1995`,
`singaporean-medisave-1984`, `indian-aanganwadi-childcare-1975`,
`filipina-ofw-domestic-worker-network-1974`, `cuban-medical-internationalism-class` (1963–),
`mrna-vaccine-platform-consortium-2020`, `info-substrate-social-platform-1995`,
`x-twitter-public-discourse-2006`, `meta-social-media-platform-2004`,
`mercado-libre-latin-america-1999`, `place:new-york-city-2000` (DM 1975–).
LM: `african-feminist-collective-class` (2001–), `idle-no-more-canada-2012` (after 3.ab),
`real-autonomy-flow-class` (2018–), `civic-cred-protocol-class` (2022–),
`mutual-aid-network-scale-class` (2020–), `open-source-pharma-collective-class` (2003–),
`extinction-rebellion-network-class` (2018–).
Verify any *other* target's era from its file, never from the date suffix. `ls data/01_raw/cards/`
before assuming absence (no `place:` for Buenos Aires, Manchester or Washington exists as of
2026-09-10). A family-(1) kind needs genuine co-liveness; a DEAD target admits only family-(2)
kinds or DECLINED prose; a dead *source* (WSPU) bounds its own outbound windows.

## How to run it

Exactly as `AUTHOR-cards-3x.md` §"How to run it": Tier-1 supervisor in an orchestrator-created
worktree; `meta-supervisor-prompt.md` MODE=AUTHOR + **Live patches** verbatim in every Sonnet
dispatch; Sonnet authors via the Agent tool, `model: sonnet`, ≤2 concurrent, no worktree isolation,
absolute worktree path given; pin every citation with `scripts/snapshot_sources.py` (the Wayback
fallback is automatic on 403/429/5xx — there is no `--wayback` flag; it does not fire on HTTP 202 or
an empty-text 200: try one alternative canonical URL, then leave unpinned with command + status in
`notes`; print monographs likewise; never a fabricated `oldid`/DOI/hash); `Commodity` gaps →
`commodity: null` + inline `[STUB]`, logged once; `parasitic_extraction` only newer-extracts-older
with `relation_direction` set, otherwise DECLINED prose + STATUS note; `gate_cards.py --targets
<ids>` pre-flight; full lightweight gate incl. PROVENANCE PIN GATE, `bootstrap_aliases.py`,
`test_ingest_e2e`, `gate_cards.py <ids>`, `uvx pre-commit run --files ...`; full suite
credentials-blanked before close-out (baseline: the latest suite line recorded in
`docs/HANDOFF_2026-09-10.md` — never lower); commit per card WITH hooks; **no push, no merge**;
`AGENT_STATE.md` per COMMON.md §3, deleted in the final commit. Banner count is a floor-and-typical,
not a cap.

## Report back

As in 3.x: branch + tip; per card pinned / unpinned-with-reason counts, couplings authored vs
declined with kinds, banners; gate + pre-commit + suite lines; surfaces logged; refusals and why;
one-line merge note (paths touched).

## Hard constraints

Never modify `schema.py`, the guide, the prompts, `brief.md`, any `findings.md`, any script, or
any existing card. Never `uv add`. Briefs, prompts and agent messages are **not citable sources**.
Order wspu + stonewall, then ada + ni-una-menos. Scratch under your scratchpad `3ac/`. Close-out:
STATUS.md §1.7.j row → 19/22, PROGRESS.md 3.ac row, v0.2-surfaces additions.
