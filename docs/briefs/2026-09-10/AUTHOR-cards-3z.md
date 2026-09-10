# Session 3.z — §1.7.j Subaltern / resistance / liberation, sub-batch 1 of ~5 (5 cards)

**Purpose:** first §1.7.j sub-batch, after §1.7.i closed at 12/12 (session 3.y). Same pattern as
`AUTHOR-cards-3x.md` / `AUTHOR-cards-3y.md` (read both), minus the tooling report. Cards are the
deliverable. Runs AFTER 3.y has merged.

## Mode and cluster

MODE=AUTHOR. Cluster: **§1.7.j Subaltern / resistance / liberation** (`batch-3-plan.md` §1.7.j,
"Slave / Maroon resistance (4)" + the first "Anti-colonial" seed). None of the 22 §1.7.j seeds is
on disk yet (verified 2026-09-10). Author exactly:

| id | era | note |
|---|---|---|
| `machine:palmares-quilombo-brazil-1605` | MM | instance; Quilombo dos Palmares ~1605–1694; author FIRST — the other Maroon cards banner against it |
| `machine:jamaica-maroons-windward-leeward-class` | MM | class; Leeward/Windward treaties 1739–1740; **persistent** (Accompong still exists) — a class whose instances outlive the plantation machine they resisted |
| `machine:saramaccan-suriname-maroons-class` | MM | class; 1762 treaty; Dutch plantation Suriname; author AFTER jamaica (banner both ways) |
| `machine:underground-railroad-1830` | MM | instance; US escape network ~1830–1865; ends with abolition — a machine whose success is its termination |
| `machine:indian-national-congress-inc-1885` | MM | instance; INC 1885–live; anti-colonial movement → ruling party (a sublimation into the state it fought); author LAST |

`DISTINCT FROM` banners required: palmares ↔ jamaica ↔ saramaccan (all three pairwise, session
siblings not on disk until committed) and each of the three vs `kingdom-of-kongo-1390` (the African
polity form they partly reproduce); underground-railroad vs `quaker-society-1648` and vs the Maroon
trio (escape *network* vs autonomous *polity*); INC vs `swadeshi-postdevelopment-india-class` (LM)
and vs `east-india-company-1600` / `indian-colonial-railway-state-1853` (the machines it opposed).
Add others the author finds nearer. Banner count is a floor-and-typical, not a cap.

## Pre-flighted cross-era sibling targets (era from `parent_machine` on disk — trust these)

MM (`t_active_start–end`): `sugar-cane-caribbean-plantation-class` (1640–),
`cotton-american-south-plantation-1793` (1793–1940), `coffee-ethiopian-then-brazilian-colombian-class`
(1450–), `kingdom-of-kongo-1390` (1390–1665), `bantu-iron-age-expansion-1000bce` (−1000–1000, DEAD),
`spanish-empire-1492` (1492–1898), `dutch-republic-1581` (1581–1795), `british-empire-state-machine-1815`
(1815–1914), `royal-navy-british-1660` (1660–), `east-india-company-1600` (1600–1858),
`east-india-company-instance-1709` (1709–1858), `mughal-revenue-jagir-system-1556` (1556–1858),
`indian-colonial-railway-state-1853` (1853–1947), `quaker-society-1648` (1648–),
`anglican-church-establishment-1534` (1534–), `roman-catholic-church-tridentine-1545` (1545–),
`us-constitutional-convention-1787` (1787–), `napoleonic-code-1804` (1804–),
`french-revolutionary-state-1789` (1789–1799), `congress-of-vienna-1815` (1815–1914),
`info-substrate-newspaper-broadcast-1830` (1830–), `info-substrate-print-gutenberg-1450` (1450–1830),
`owenite-cooperatives-1825` (1825–1855), `socialist-international-second-1889` (1889–1914),
`mm-25-trade-union-act-1871` (1871–), `hindu-marriage-act-india-1955` (1955–),
`jee-iit-indian-engineering-exam-1961` (1961–), `us-railway-land-grants-1862` (1862–2026).
LM: `swadeshi-postdevelopment-india-class` (1905–), `community-radio-india-class` (1947–),
`ubuntu-cooperatives-southern-africa-class` (1988–), `mutual-aid-network-scale-class` (2020–),
`mutual-aid-protocol-extension-class` (2018–), `agroforestry-cooperative-class` (2001–).
DM: `indian-aanganwadi-childcare-1975` (1975–).
Places on disk (era, window): `place:amsterdam-1650` (MM 1602–1750), `place:johannesburg-1886-2025` (DM 1886–null), `place:lagos-2000-2025` (DM 2000–null), `place:lisbon-1500-1580` (MM 1500–1580), `place:london-1900` (MM 1815–1914), `place:mumbai-1850-2025` (DM 1854–null), `place:new-york-city-2000` (DM 1975–null). Any other `place:` must be checked with `grep -l '^is_place: true' data/01_raw/cards/*.yaml`.
Verify any *other* target's era from its file, never from the date suffix. `ls data/01_raw/cards/`
before assuming absence. A family-(1) kind needs genuine co-liveness; a DEAD target admits only
family-(2) kinds (inheritance / `structural_homology`) or DECLINED prose. Palmares (1605–1694) is
itself dead: its outbound edges must respect its own `t_active_end`.

## How to run it

Exactly as `AUTHOR-cards-3x.md` §"How to run it": Tier-1 supervisor in an orchestrator-created
worktree; `meta-supervisor-prompt.md` MODE=AUTHOR + **Live patches** verbatim in every Sonnet
dispatch; Sonnet authors via the Agent tool, `model: sonnet`, ≤2 concurrent, no worktree isolation,
absolute worktree path given; order palmares + jamaica, then saramaccan + underground-railroad, then
INC; pin every citation with `scripts/snapshot_sources.py` (Wikipedia `--wikipedia`, URL/DOI, PDF,
the Wayback fallback is AUTOMATIC on 403/429/5xx and connection errors — there is no `--wayback`
flag; it does NOT fire on HTTP 202 placeholders or a 200 that extracts to no text, so for those try
one alternative canonical URL, then leave unpinned with the command + status in `notes`;
historiography will lean on print monographs — those leave the pin fields
unset with a `notes` reason, never a fabricated `oldid`/DOI/hash); the `Commodity` enum has no
"enslaved persons" or "escaped persons" member — use `commodity: null` + inline `[STUB]` and log the
gap once in the surfaces file; `parasitic_extraction` only where the newer machine extracts from the
older and `relation_direction` says so, otherwise DECLINED prose + STATUS note; `gate_cards.py
--targets <ids>` pre-flight; full lightweight gate incl. PROVENANCE PIN GATE, `bootstrap_aliases.py`,
`test_ingest_e2e`, `gate_cards.py <ids>`, `uvx pre-commit run --files ...`; full suite
credentials-blanked before close-out (baseline: the line recorded in `docs/HANDOFF_2026-09-10.md`
for the 3.y merge — never lower); commit per card WITH hooks; **no push, no merge**; `AGENT_STATE.md`
per COMMON.md §3, deleted in the final commit; scratch under your scratchpad `3z/`. Close-out:
STATUS.md §1.7.j row → 5/22, PROGRESS.md 3.z row, v0.2-surfaces additions.

## Report back

As in 3.x: branch + tip; per card pinned / unpinned-with-reason counts, couplings authored vs
declined with kinds, banners; gate + pre-commit + suite lines; surfaces logged; refusals and why.

## Hard constraints

Never modify `schema.py`, the guide, the prompts, `brief.md`, any `findings.md`, any script, or
any existing card. Never `uv add`. Briefs, prompts and agent messages are **not citable sources**.
