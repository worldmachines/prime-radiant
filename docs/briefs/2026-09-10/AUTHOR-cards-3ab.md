# Session 3.ab — §1.7.j Subaltern / resistance / liberation, sub-batch 3 of 5 (5 cards)

**Purpose:** third §1.7.j sub-batch. Same pattern as `AUTHOR-cards-3x.md` / `AUTHOR-cards-3z.md` /
`AUTHOR-cards-3aa.md` (read all three), minus the tooling report. Cards are the deliverable. Runs
AFTER 3.aa has merged (main then carries the 3.z Maroon/INC cards and the 3.aa ANC / Viet Minh /
FLN / M-26-7 / NAACP cards).

## Mode and cluster

MODE=AUTHOR. Cluster: **§1.7.j** (`batch-3-plan.md` §1.7.j, "Civil-rights infrastructure" minus
NAACP + "Indigenous rights / land-back"). Author exactly:

| id | era | note |
|---|---|---|
| `machine:sncc-snic-1960` | MM | instance; SNCC 1960–~1970 (plus SCLC as the seed's pairing — the card is SNCC; SCLC goes in `notable_instances`/prose); short-lived; banner vs `naacp-civil-rights-1909` (direct action vs litigation); author FIRST |
| `machine:black-panther-party-1966` | MM | instance; 1966–1982; armed self-defence + survival programmes (breakfast, clinics) — the *programmes* are the throughput; banner vs SNCC and vs `jamaica-maroons-windward-leeward-class` (armed autonomy, different form) |
| `machine:american-indian-movement-aim-1968` | MM | instance; 1968–live (diminished); Wounded Knee 1973; banner vs Black Panthers (same decade, same tactic family, different sovereignty claim); author AFTER panthers |
| `machine:un-drips-indigenous-2007` | DM | instance; UNDRIP 2007–live; a *declaration* machine — outputs are legal-normative text and its uptake; banner vs AIM (movement vs instrument) and vs `indigenous-data-sovereignty-class` (LM) |
| `machine:idle-no-more-canada-2012` | LM | instance; 2012–live; Indigenous-led, network-form; **LM card: every field needs an EXTRAP component per guide §LM rules**; banner vs AIM (network vs organisation) and vs UNDRIP; author LAST |

Banner count is a floor-and-typical, not a cap.

## Pre-flighted cross-era sibling targets (era from `parent_machine` on disk — trust these)

MM (`t_active_start–end`): `naacp-civil-rights-1909` (on disk after 3.aa), `underground-railroad-1830`
(DEAD ~1865, on disk after 3.z), `us-constitutional-convention-1787` (1787–),
`us-new-deal-admin-state-1933` (1933–), `us-interstate-highway-system-1956` (1956–),
`urban-streetcar-systems-1888` (1888–), `broadcast-media-bbc-rca-1922` (1922–),
`info-substrate-newspaper-broadcast-1830` (1830–), `hudsons-bay-company-1670` (1670–),
`treaty-of-tordesillas-1494` (1494–1750, DEAD), `socialist-international-second-1889` (1889–1914),
`mm-25-trade-union-act-1871` (1871–), `anglican-church-establishment-1534` (1534–),
`roman-catholic-church-tridentine-1545` (1545–), `post-humboldtian-research-university-1810` (1810–),
`pan-american-union-1890` (1890–), `bismarckian-welfare-apparatus-1883` (1883–),
`jamaica-maroons-windward-leeward-class` / `saramaccan-suriname-maroons-class` (after 3.z),
`african-national-congress-anc-1912` (after 3.aa).
DM: `info-substrate-social-platform-1995` (1995–), `meta-social-media-platform-2004`,
`x-twitter-public-discourse-2006`, `reddit-community-platform-2005`, `conservation-ngo-1960`,
`climate-cop-coordination-system-1995`, `ipcc-climate-science-machine-1988`,
`gay-marriage-legalization-2015-class` (2001–), `university-platform-bayh-dole-1980`,
`congolese-cobalt-mining-class` (2002–), `place:new-york-city-2000` (DM 1975–).
LM: `indigenous-data-sovereignty-class` (2016–), `community-land-trust-class` (1984–),
`mutual-aid-network-scale-class` (2020–), `mutual-aid-protocol-extension-class` (2018–),
`mutual-aid-disaster-relief-instance-2017`, `extinction-rebellion-network-class` (2018–),
`climate-emergency-org-class` (2019–), `bioregional-rewilding-2020`,
`rewilding-project-network-class` (2000–), `pacific-climate-resilience-network-class` (1971–),
`african-feminist-collective-class` (2001–), `ubuntu-cooperatives-southern-africa-class` (1988–).
Verify any *other* target's era from its file, never from the date suffix. `ls data/01_raw/cards/`
before assuming absence (no `place:` for Oakland, Chicago, Ottawa, Pine Ridge or Geneva exists as of
2026-09-10). A family-(1) kind needs genuine co-liveness; a DEAD target admits only family-(2)
kinds or DECLINED prose; a dead *source* (SNCC, Panthers) bounds its own outbound windows.

## How to run it

Exactly as `AUTHOR-cards-3x.md` §"How to run it": Tier-1 supervisor in an orchestrator-created
worktree; `meta-supervisor-prompt.md` MODE=AUTHOR + **Live patches** verbatim in every Sonnet
dispatch; Sonnet authors via the Agent tool, `model: sonnet`, ≤2 concurrent, no worktree isolation,
absolute worktree path given; order sncc + panthers, then aim + undrip, then idle-no-more; pin every
citation with `scripts/snapshot_sources.py` (the Wayback fallback is automatic on 403/429/5xx —
there is no `--wayback` flag; it does not fire on HTTP 202 or an empty-text 200: try one
alternative canonical URL, then leave unpinned with command + status in `notes`; print monographs
likewise; never a fabricated `oldid`/DOI/hash); `Commodity` gaps → `commodity: null` + inline
`[STUB]`, logged once; `parasitic_extraction` only newer-extracts-older with `relation_direction`
set, otherwise DECLINED prose + STATUS note; `gate_cards.py --targets <ids>` pre-flight; full
lightweight gate incl. PROVENANCE PIN GATE, `bootstrap_aliases.py`, `test_ingest_e2e`,
`gate_cards.py <ids>`, `uvx pre-commit run --files ...`; full suite credentials-blanked before
close-out (baseline: the line recorded in `docs/HANDOFF_2026-09-10.md` for the 3.aa merge — never
lower); commit per card WITH hooks; **no push, no merge**; `AGENT_STATE.md` per COMMON.md §3,
deleted in the final commit; scratch under your scratchpad `3ab/`. Close-out: STATUS.md §1.7.j row
→ 15/22, PROGRESS.md 3.ab row, v0.2-surfaces additions.

## Report back

As in 3.x: branch + tip; per card pinned / unpinned-with-reason counts, couplings authored vs
declined with kinds, banners; gate + pre-commit + suite lines; surfaces logged; refusals and why;
one-line merge note (paths touched).

## Hard constraints

Never modify `schema.py`, the guide, the prompts, `brief.md`, any `findings.md`, any script, or
any existing card. Never `uv add`. Briefs, prompts and agent messages are **not citable sources**.
