# Session 3.ae — §1.7.k Ecclesiastical / spiritual-administration, sub-batch 1 of 3 (5 cards)

**Purpose:** first §1.7.k sub-batch — the five scholarly-legal *class* machines. Same pattern as
`AUTHOR-cards-3x.md` (read it and the latest merged §1.7.j brief), minus the tooling report. Runs
AFTER §1.7.j closes (3.ad merged).

## Mode and cluster

MODE=AUTHOR. Cluster: **§1.7.k** (`batch-3-plan.md` §1.7.k; none of its 15 seeds is on disk as of
2026-09-10). Author exactly:

| id | era | note |
|---|---|---|
| `machine:talmud-yeshiva-system-class` | MM | class; rabbinic-scholarly economy; banner vs `second-temple-judaism-rabbinic-70` (the institution vs its pedagogical machine — say precisely what this card adds); author FIRST |
| `machine:shariah-madrasah-system-class` | MM | class; legal-pedagogical; banner vs talmud-yeshiva (session sibling) and vs `caliphate-abbasid-administration-750` |
| `machine:hindu-brahmin-vedic-system-class` | MM | class; scholarly + ritual; banner vs `hindu-vedic-panchanga-calendar-class` and vs the two above |
| `machine:sufi-tariqas-naqshbandi-class` | MM | class; Naqshbandi + Qadiri + Chishti + Mevlevi as `notable_instances`; banner vs shariah-madrasah (orders vs law schools) and vs `buddhist-sangha-monastic-economy-500bce` |
| `machine:daoist-temples-zhengyi-quanzhen-class` | MM | class; Zhengyi + Quanzhen orders + folk religion; banner vs `buddhist-sangha-monastic-economy-500bce` and vs sufi-tariqas (order-form across religions — likely `parallel_class`); author LAST |

The five are one another'"'"'s nearest neighbours: every card banners against at least two session
siblings. Use `parallel_class` (intra-era, symmetric) for the order-vs-order and school-vs-school
resemblances; reserve `structural_homology` for cross-era ones.

## Pre-flighted cross-era sibling targets (era from `parent_machine` on disk — trust these)

MM (`t_active_start–end`): `second-temple-judaism-rabbinic-70` (70–), `buddhist-sangha-monastic-economy-500bce`
(−500–), `roman-catholic-church-tridentine-1545` (1545–), `papal-states-administration-756` (756–1870),
`jesuit-society-of-jesus-1540` (1540–), `eastern-orthodox-patriarchate-1054` (1054–),
`anglican-church-establishment-1534` (1534–), `lutheran-reformation-1517` (1517–),
`calvinist-geneva-1541` (1541–), `quaker-society-1648` (1648–), `inquisition-spanish-1478` (1478–1834),
`caliphate-abbasid-administration-750` (750–1258), `ottoman-millet-system-1453` (1453–1839),
`ottoman-tanzimat-1839` (1839–1876), `safavid-persia-twelver-1501` (1501–1722),
`hajj-saudi-administration-class` (1926–), `hijri-islamic-calendar-622` (622–),
`hawala-islamic-financial-network-class` (750–), `hindu-vedic-panchanga-calendar-class` (400–),
`hindu-marriage-act-india-1955` (1955–), `mughal-revenue-jagir-system-1556` (1556–1858),
`korean-joseon-yangban-1392` (1392–1897), `tibetan-ganden-phodrang-1642` (1642–1959),
`khmer-angkor-temple-state-802` (802–1431), `tang-grand-canal-china-605` (605–1901),
`qing-republican-modernization-1861` (1861–1949), `tokugawa-bakuhan-shogunate-1603` (1603–1868),
`meiji-japanese-state-1868` (1868–1912), `japanese-zaibatsu-1880` (1880–),
`university-medieval-bologna-1088` (1088–1810), `post-humboldtian-research-university-1810` (1810–),
`info-substrate-print-gutenberg-1450` (1450–1830), `encyclopaedia-britannica-1768` (1768–),
`day-of-the-dead-dia-de-muertos-class` (1521–), `byzantine-imperial-administration-330` (330–1453),
`holy-roman-empire-habsburg-1438` (1438–1806), `songhai-empire-askia-1493` (1493–1591),
`mongol-yuan-pax-mongolica-1206` (1206–1368), `yakuza-japanese-boryokudan-class` (1700–).
DM: `info-substrate-social-platform-1995`, `meta-social-media-platform-2004`,
`youtube-video-platform-2005`, `eu-gdpr-regulatory-apparatus-2018`, `lazarus-group-north-korean-apt-class`
(2009–), `indian-aanganwadi-childcare-1975`, `place:mumbai-1850-2025` (DM 1854–), `place:dubai-2000-2020`.
LM: `community-radio-india-class` (1947–), `swadeshi-postdevelopment-india-class` (1905–),
`university-open-knowledge-LM-EXTRAP` (2012–), `mutual-aid-network-scale-class` (2020–).
No `place:` for Jerusalem, Mecca, Varanasi, Lhasa, Salt Lake City, Haifa, Tay Ninh or Tokyo-now
exists as of 2026-09-10 (`place:tokyo-1960-1990` is MM 1960–1990).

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
not a cap. Verify any *other* target's era from its file, never from the date suffix;
`ls data/01_raw/cards/` before assuming absence. A family-(1) kind needs genuine co-liveness; a
DEAD target admits only family-(2) kinds or DECLINED prose.

## Report back

As in 3.x: branch + tip; per card pinned / unpinned-with-reason counts, couplings authored vs
declined with kinds, banners; gate + pre-commit + suite lines; surfaces logged; refusals and why;
one-line merge note (paths touched).

## Hard constraints

Never modify `schema.py`, the guide, the prompts, `brief.md`, any `findings.md`, any script, or
any existing card. Never `uv add`. Briefs, prompts and agent messages are **not citable sources**.
Order talmud + shariah, then brahmin + sufi, then daoist. Scratch under your scratchpad `3ae/`.
Close-out: STATUS.md §1.7.k row → 5/15, PROGRESS.md 3.ae row, v0.2-surfaces additions.
