# Session 3.ad — §1.7.j Subaltern / resistance / liberation, sub-batch 5 of 5 (3 cards)

**Purpose:** last §1.7.j sub-batch ("Trade unions / class-struggle"); closes the cluster at 22/22.
Same pattern as `AUTHOR-cards-3x.md` / `AUTHOR-cards-3ac.md` (read both). Runs AFTER 3.ac has merged.

## Mode and cluster

MODE=AUTHOR. Cluster: **§1.7.j** (`batch-3-plan.md` §1.7.j, "Trade unions / class-struggle (3)").
Author exactly:

| id | era | note |
|---|---|---|
| `machine:iww-wobblies-1905` | MM | instance; 1905–live (diminished after 1920s — say so, do not kill it); one-big-union; banner vs `mm-25-trade-union-act-1871` (legal frame vs union) and vs `socialist-international-second-1889`; author FIRST |
| `machine:indian-aituc-citu-trade-union-class` | MM | class; AITUC 1920 / INTUC 1947 / CITU 1970 as one pluralised-labour class (instances in `notable_instances`); banner vs IWW and vs `indian-national-congress-inc-1885` (INTUC is its labour wing) |
| `machine:south-african-cosatu-1985` | DM | instance; 1985–live; anti-apartheid → tripartite-alliance labour; banner vs `african-national-congress-anc-1912` (alliance partner, not the same machine) and vs the Indian class; author LAST |

## Pre-flighted cross-era sibling targets (era from `parent_machine` on disk — trust these)

MM (`t_active_start–end`): `mm-25-trade-union-act-1871` (1871–), `socialist-international-second-1889`
(1889–1914), `owenite-cooperatives-1825` (1825–1855), `ford-motor-system-1908` (1908–1980),
`us-steel-corporation-1901` (1901–), `manchester-cotton-mill-complex-1780` (1780–1960),
`indian-colonial-railway-state-1853` (1853–1947), `indian-national-congress-inc-1885` (after 3.z),
`african-national-congress-anc-1912` (after 3.aa), `witwatersrand-gold-mining-1886` (1886–),
`us-new-deal-admin-state-1933` (1933–), `bismarckian-welfare-apparatus-1883` (1883–),
`us-railway-land-grants-1862` (1862–2026), `black-panther-party-1966` (DEAD 1982, after 3.ab).
DM: `congolese-cobalt-mining-class` (2002–), `foxconn-global-assembly-platform-1988`,
`uber-rideshare-gig-platform-2009`, `filipina-ofw-domestic-worker-network-1974`,
`place:johannesburg-1886-2025` (DM 1886–), `place:mumbai-1850-2025` (DM 1854–).
LM: `ubuntu-cooperatives-southern-africa-class` (1988–), `mondragon-cooperative-corporation-1956`,
`platform-cooperative-federation-class` (2016–), `cooperative-platform-class` (2013–),
`swadeshi-postdevelopment-india-class` (1905–).
Verify any *other* target's era from its file, never from the date suffix. `ls data/01_raw/cards/`
before assuming absence. A family-(1) kind needs genuine co-liveness; a DEAD target admits only
family-(2) kinds or DECLINED prose.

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
Order iww + aituc-citu, then cosatu. Scratch under your scratchpad `3ad/`. Close-out: STATUS.md
§1.7.j row → 22/22 (cluster complete), PROGRESS.md 3.ad row, v0.2-surfaces additions.
