# Session 3.al — §1.7.m Surveillance / security / private-military, sub-batch 2 of 3 (4 cards)

**Purpose:** second §1.7.m sub-batch — DM state security and population-scale surveillance. Same
pattern as `AUTHOR-cards-3x.md` / `AUTHOR-cards-3ak.md` (read both). Runs AFTER 3.ak has merged.

## Mode and cluster

MODE=AUTHOR. Cluster: **§1.7.m**. Author exactly:

| id | era | note |
|---|---|---|
| `machine:mss-china-state-security-1983` | DM | instance; 1983–live; banner vs `kgb-fsb-svr-russian-intelligence-class` (after 3.ak) and vs `chinese-social-credit-system-2014` (session sibling: security organ vs civil scoring apparatus); author FIRST |
| `machine:us-nsa-section-702-surveillance-2008` | DM | instance; FISA §702 2008–live (the *statutory programme*, with PRISM/Upstream in `notable_instances`); banner vs `five-eyes-anglo-intelligence-1946` (after 3.ak; the alliance vs one member'"'"'s domestic-legal programme) and vs `eu-gdpr-regulatory-apparatus-2018` (the counter-machine) |
| `machine:indian-aadhaar-biometric-id-2009` | DM | instance; 2009–live; ~1.3 bn enrolments as the state variable; banner vs social-credit (identity rail vs scoring) and vs `indian-aanganwadi-childcare-1975` (a welfare machine now gated by it — `substrate_provision`) |
| `machine:chinese-social-credit-system-2014` | DM | instance; 2014–live; local pilots → national; carry the "unified score" dispute honestly (much reporting overstated it); banner vs aadhaar and vs mss; author LAST |

## Pre-flighted cross-era sibling targets (era from `parent_machine` on disk — trust these)

MM (`t_active_start–end`): `westphalian-nation-state-1648` (1648–), `military-standing-louis-xiv-1660`
(1660–1793, DEAD), `military-conscript-levee-1793` (1793–), `military-mercantile-1300` (1300–1650, DEAD),
`royal-navy-british-1660` (1660–), `british-empire-state-machine-1815` (1815–1914, DEAD),
`east-india-company-1600` (1600–1858, DEAD), `soviet-gosplan-1921` (1921–1991, DEAD),
`ussr-military-industrial-complex-1930` (1930–), `us-new-deal-admin-state-1933` (1933–),
`us-constitutional-convention-1787` (1787–), `federal-reserve-system-1913` (1913–),
`bretton-woods-system-1944` (1944–1971, DEAD), `world-bank-imf-complex-1944` (1944–),
`krupp-armaments-1811` (1811–), `dupont-chemicals-corporation-1802` (1802–), `us-steel-corporation-1901`
(1901–), `standard-oil-1870` (1870–1911, DEAD), `mughal-revenue-jagir-system-1556` (1556–1858, DEAD),
`indian-colonial-railway-state-1853` (1853–1947, DEAD), `indian-national-congress-inc-1885` (1885–),
`ottoman-millet-system-1453` (1453–1839, DEAD), `safavid-persia-twelver-1501` (1501–1722, DEAD),
`mamluk-egypt-bahri-1250` (1250–1517, DEAD), `mongol-yam-relay-postal-1226` (1226–1368, DEAD),
`opium-bengal-china-trade-class` (1793–1917, DEAD), `witwatersrand-gold-mining-1886` (1886–),
`suez-canal-1869` (1869–), `panama-canal-1914` (1914–), `container-shipping-sealand-1956` (1956–),
`hawala-islamic-financial-network-class` (750–), `italian-mafia-cosa-nostra-class`,
`bletchley-park-cryptanalysis-1939` (1939–1946 DEAD, on disk after 3.aj),
`african-national-congress-anc-1912` (after 3.aa), `place:berlin-1871-1914` (MM).
DM: `military-drone-and-cyber-2000`, `lazarus-group-north-korean-apt-class` (2009–),
`conti-ransomware-collective-2020` (2020–2022, DEAD), `russian-bratva-organized-crime-1991`,
`russian-laundromat-money-laundering-2008` (2010–2014, DEAD), `wagner`-adjacent: `congolese-cobalt-mining-class`
(2002–), `offshore-tax-haven-cayman-bvi-class` (1961–), `swift-network-1973`, `coinbase-crypto-exchange-2012`,
`visa-mastercard-payment-rails` (1958–), `eu-gdpr-regulatory-apparatus-2018`,
`icann-ietf-w3c-internet-governance-1998` (1986–), `meta-social-media-platform-2004`, `facebook-instance-2004`,
`google-search-advertising-1998`, `google-deepmind-ai-lab-2014`, `aws-cloud-infrastructure-2006`,
`microsoft-azure-cloud-2010`, `cloudflare-internet-middleware-2010`, `bytedance-tiktok-algorithm-2012`,
`tencent-superapp-platform-1998`, `alibaba-commerce-ecosystem-1999`, `belt-road-infrastructure-initiative-2013`,
`brics-informal-coordination-2009`, `indian-aanganwadi-childcare-1975`, `diffie-hellman-rsa-public-key-1976`
(after 3.aj), `south-african-cosatu-1985` (after 3.ad), `place:dubai-2000-2020`, `place:hong-kong-1980-2020`,
`place:shanghai-1990-2020`, `place:bangalore-bengaluru-1990-2025`, `place:johannesburg-1886-2025`,
`place:cairo-1800-2025` (DM 1805–), `place:dhaka-1971-2025`, `place:lagos-2000-2025`.
LM: `civic-data-trust-class` (2018–), `indigenous-data-sovereignty-class` (2016–),
`decentralized-identity-protocol-class` (2016–), `capture-resistance-protocol-class` (2014–),
`capture-resistant-ai-infrastructure-class` (2022–), `public-interest-internet-archive-class` (1996–).
No `place:` for Moscow, Beijing, Islamabad, Tel Aviv, Washington, Fort Meade or Pretoria exists as
of 2026-09-10.

## How to run it

Exactly as `AUTHOR-cards-3x.md` §"How to run it": Tier-1 supervisor in an orchestrator-created
worktree; `meta-supervisor-prompt.md` MODE=AUTHOR + **Live patches** verbatim in every Sonnet
dispatch; Sonnet authors via the Agent tool, `model: sonnet`, ≤2 concurrent, no worktree isolation,
absolute worktree path given; pin every citation with `scripts/snapshot_sources.py` (the Wayback
fallback is automatic on 403/429/5xx — there is no `--wayback` flag; it does not fire on HTTP 202 or
an empty-text 200: try one alternative canonical URL, then leave unpinned with command + status in
`notes`; print monographs likewise; never a fabricated `oldid`/DOI/hash); `Commodity` gaps →
`commodity: null` + inline `[STUB]`, logged once (this cluster will hit it for intelligence product,
diverted materiel and contracted violence — the 3.x surface); `collapse_mode` left unset (with a
note) rather than forced when no member fits; `parasitic_extraction` only newer-extracts-older with
`relation_direction` set, otherwise DECLINED prose + STATUS note; `gate_cards.py --targets <ids>`
pre-flight; full lightweight gate incl. PROVENANCE PIN GATE, `bootstrap_aliases.py`,
`test_ingest_e2e`, `gate_cards.py <ids>`, `uvx pre-commit run --files ...`; full suite
credentials-blanked before close-out (baseline: the latest suite line recorded in
`docs/HANDOFF_2026-09-10.md` — never lower); commit per card WITH hooks; **no push, no merge**;
`AGENT_STATE.md` per COMMON.md §3, deleted in the final commit; do not end your turn while a card
is uncommitted or before the report is written. Banner count is a floor-and-typical, not a cap; the
650–900 line budget is known not to fit dense clusters — never trim sourced content to meet it.
Verify any *other* target's era from its file, never from the date suffix; `ls data/01_raw/cards/`
before assuming absence. A family-(1) kind needs genuine co-liveness; a DEAD target admits only
family-(2) kinds or DECLINED prose; a dead *source* bounds its own outbound windows. Sourcing
discipline for this cluster: official histories, declassified releases, court filings, UN reports
and named investigative journalism; no figure from an agency's own claim without saying so.

## Report back

As in 3.x: branch + tip; per card pinned / unpinned-with-reason counts, couplings authored vs
declined with kinds, banners; gate + pre-commit + suite lines; surfaces logged; refusals and why;
one-line merge note (paths touched).

## Hard constraints

Never modify `schema.py`, the guide, the prompts, `brief.md`, any `findings.md`, any script, or
any existing card. Never `uv add`. Briefs, prompts and agent messages are **not citable sources**.
Order mss + nsa-702, then aadhaar + social-credit. Scratch under your scratchpad `3al/`.
Close-out: STATUS.md §1.7.m row → 9/14, PROGRESS.md 3.al row, v0.2-surfaces additions.
