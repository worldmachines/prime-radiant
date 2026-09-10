# Session 3.aa — §1.7.j Subaltern / resistance / liberation, sub-batch 2 of 5 (5 cards)

**Purpose:** second §1.7.j sub-batch. Same pattern as `AUTHOR-cards-3x.md` / `AUTHOR-cards-3z.md`
(read both), minus the tooling report. Cards are the deliverable. Runs AFTER 3.z has merged (main
then carries palmares, jamaica-maroons, saramaccan, underground-railroad, INC).

## Mode and cluster

MODE=AUTHOR. Cluster: **§1.7.j** (`batch-3-plan.md` §1.7.j, "Anti-colonial / independence (5)" minus
INC, plus the first "Civil-rights infrastructure" seed). Author exactly:

| id | era | note |
|---|---|---|
| `machine:african-national-congress-anc-1912` | MM | instance; 1912–live; movement → ruling party 1994 — the same sublimation shape as INC (banner against it); author FIRST |
| `machine:vietnamese-viet-minh-1941` | MM | instance; 1941–1951 formally (folded into the Lien Viet / DRV state) — set `t_active_end` honestly and say so; anti-French → anti-American continuity is the successor state's, not this machine's |
| `machine:algerian-fln-1954` | MM | instance; 1954–live (FLN is still a party) — the *war* ended 1962; the *machine* did not; banner against viet-minh |
| `machine:cuban-26-of-july-movement-1953` | DM | instance; 1953–1965 (merged into the PCC) — short-lived; guerrilla-to-state; author AFTER viet-minh (banner both ways: same shape, different era) |
| `machine:naacp-civil-rights-1909` | MM | instance; 1909–live; legal-strategy machine (litigation as the throughput); author LAST; banner vs `underground-railroad-1830` and vs ANC (rights litigation vs liberation movement) |

`DISTINCT FROM` banners required as noted above, plus each anti-colonial card vs
`indian-national-congress-inc-1885` (on disk after 3.z) and `socialist-international-second-1889`
(1889–1914, the internationalist form they did not take). Banner count is a floor-and-typical, not
a cap.

## Pre-flighted cross-era sibling targets (era from `parent_machine` on disk — trust these)

MM (`t_active_start–end`): `british-empire-state-machine-1815` (1815–1914),
`french-revolutionary-state-1789` (1789–1799, DEAD), `military-conscript-levee-1793` (1793–),
`military-standing-louis-xiv-1660` (1660–1793, DEAD), `grandes-ecoles-concours-france-1794` (1794–),
`congress-of-vienna-1815` (1815–1914), `socialist-international-second-1889` (1889–1914),
`soviet-gosplan-1921` (1921–1991), `ussr-military-industrial-complex-1930` (1930–),
`bretton-woods-system-1944` (1944–1971), `world-bank-imf-complex-1944` (1944–),
`pan-american-union-1890` (1890–), `sugar-cane-caribbean-plantation-class` (1640–),
`cotton-american-south-plantation-1793` (1793–1940), `witwatersrand-gold-mining-1886` (1886–),
`us-constitutional-convention-1787` (1787–), `us-new-deal-admin-state-1933` (1933–),
`us-postal-service-1775` (1775–), `info-substrate-newspaper-broadcast-1830` (1830–),
`broadcast-media-bbc-rca-1922` (1922–), `anglican-church-establishment-1534` (1534–),
`roman-catholic-church-tridentine-1545` (1545–), `jesuit-society-of-jesus-1540` (1540–),
`mm-25-trade-union-act-1871` (1871–), `suez-canal-1869` (1869–), `kingdom-of-kongo-1390`
(1390–1665, DEAD), `indian-colonial-railway-state-1853` (1853–1947), plus the 3.z cards
(`indian-national-congress-inc-1885`, `palmares-quilombo-brazil-1605` DEAD 1694,
`jamaica-maroons-windward-leeward-class`, `saramaccan-suriname-maroons-class`,
`underground-railroad-1830` DEAD ~1865).
DM: `cuban-medical-internationalism-class` (1963–), `brics-informal-coordination-2009`,
`military-drone-and-cyber-2000`, `info-substrate-social-platform-1995`,
`meta-social-media-platform-2004`, `place:johannesburg-1886-2025` (DM 1886–), `place:lagos-2000-2025`.
LM: `ubuntu-cooperatives-southern-africa-class` (1988–), `swadeshi-postdevelopment-india-class`
(1905–), `community-radio-india-class` (1947–), `indigenous-data-sovereignty-class` (2016–).
Verify any *other* target's era from its file, never from the date suffix. `ls data/01_raw/cards/`
before assuming absence (no `place:` for Hanoi, Algiers, Havana or Pretoria exists as of
2026-09-10). A family-(1) kind needs genuine co-liveness; a DEAD target admits only family-(2)
kinds or DECLINED prose; a dead *source* (viet-minh, m-26-7) bounds its own outbound windows.

## How to run it

Exactly as `AUTHOR-cards-3x.md` §"How to run it": Tier-1 supervisor in an orchestrator-created
worktree; `meta-supervisor-prompt.md` MODE=AUTHOR + **Live patches** verbatim in every Sonnet
dispatch; Sonnet authors via the Agent tool, `model: sonnet`, ≤2 concurrent, no worktree isolation,
absolute worktree path given; order anc + viet-minh, then fln + m-26-7, then naacp; pin every
citation with `scripts/snapshot_sources.py` (print monographs leave pin fields unset with a `notes`
reason — never a fabricated `oldid`/DOI/hash); `Commodity` gaps → `commodity: null` + inline `[STUB]`,
logged once; `parasitic_extraction` only newer-extracts-older with `relation_direction` set,
otherwise DECLINED prose + STATUS note; `gate_cards.py --targets <ids>` pre-flight; full lightweight
gate incl. PROVENANCE PIN GATE, `bootstrap_aliases.py`, `test_ingest_e2e`, `gate_cards.py <ids>`,
`uvx pre-commit run --files ...`; full suite credentials-blanked before close-out (baseline: the line
recorded in `docs/HANDOFF_2026-09-10.md` for the 3.z merge — never lower); commit per card WITH
hooks; **no push, no merge**; `AGENT_STATE.md` per COMMON.md §3, deleted in the final commit; scratch
under your scratchpad `3aa/`. Close-out: STATUS.md §1.7.j row → 10/22, PROGRESS.md 3.aa row,
v0.2-surfaces additions.

## Report back

As in 3.x: branch + tip; per card pinned / unpinned-with-reason counts, couplings authored vs
declined with kinds, banners; gate + pre-commit + suite lines; surfaces logged; refusals and why.

## Hard constraints

Never modify `schema.py`, the guide, the prompts, `brief.md`, any `findings.md`, any script, or
any existing card. Never `uv add`. Briefs, prompts and agent messages are **not citable sources**.
