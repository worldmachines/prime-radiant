# Session 3.x — §1.7.i Criminal / shadow-economy, sub-batch 1 of 2 (4 cards)

**Purpose:** authoring resumes at scale after the provenance cohort, the 3.w smoke test and
remediation R1+R2 (all merged, main ≥ `81afb1e`). The cards are the deliverable. Follow the 3.w
pattern (`docs/briefs/2026-09-10/SMOKE-cards-3w.md`) minus the tooling report.

## Mode and cluster

MODE=AUTHOR. Cluster: **§1.7.i Criminal / shadow-economy** (seed list
`phase-1-TODO-cards/outputs/batch-3-plan.md` §1.7.i, line ~577). Already on disk from 3.w — do NOT
re-author, DO use as siblings: `hawala-islamic-financial-network-class` (MM),
`offshore-tax-haven-cayman-bvi-class` (DM), `medellin-cartel-pablo-escobar-1976` (DM),
`sinaloa-cartel-narcotraffic-1989` (DM). Author exactly these four:

| id | era | note |
|---|---|---|
| `machine:italian-mafia-cosa-nostra-class` | MM | class; Sicilian origin + Italian-American commission structure; labour racketeering |
| `machine:yakuza-japanese-boryokudan-class` | MM | class; **ASCII id** (seed list writes `bōryokudan`; ids are ASCII on disk — record the deviation in the STATUS row) |
| `machine:triads-hong-kong-chinese-class` | MM | class; 14K / Sun Yee On / Wo Shing Wo; diaspora |
| `machine:russian-bratva-organized-crime-1991` | DM | instance; post-USSR; vory v zakone; author LAST — it inherits from MM state collapse and couples to the DM offshore/laundering siblings |

Three MM classes + one DM instance. The three MM classes are each other's nearest neighbours:
every one of them MUST carry a `DISTINCT FROM` banner against the other two (session siblings, NOT
on disk until committed) and against `hawala-islamic-financial-network-class`.

## Pre-flighted cross-era sibling targets (era read from `parent_machine` on disk — trust these)

MM (`t_active_start–end`): `medieval-guilds-european-1100` (1100–1835),
`italian-city-state-banking-medici-1397` (1397–1494), `tokugawa-bakuhan-shogunate-1603`
(1603–1868), `meiji-japanese-state-1868` (1868–1912), `japanese-zaibatsu-1880` (1880–),
`opium-bengal-china-trade-class` (1793–1917), `income-tax-16th-amendment-1913` (1913–),
`us-new-deal-admin-state-1933` (1933–), `soviet-gosplan-1921` (1921–1991),
`ussr-military-industrial-complex-1930` (1930–), `container-shipping-sealand-1956` (1956–),
`hawala-islamic-financial-network-class`, `westphalian-nation-state-1648` (1648–),
`hong-kong-cinema-shaw-1958` (1958–), `place:tokyo-1960-1990`, `place:london-1900` (1815–1914).
DM: `sinaloa-cartel-narcotraffic-1989`, `medellin-cartel-pablo-escobar-1976`,
`offshore-tax-haven-cayman-bvi-class` (1961–), `central-bank-fiat-post-nixon-1971`,
`swift-network-1973`, `coinbase-crypto-exchange-2012`, `joint-stock-company-platform-1980`,
`military-drone-and-cyber-2000`, `uber-rideshare-gig-platform-2009`,
`tencent-superapp-platform-1998`, `place:hong-kong-1980-2020`, `place:shanghai-1990-2020`,
`place:new-york-city-2000` (1975–), `place:dubai-2000-2020`, `place:mexico-city-1500-2025` (DM).
Verify any *other* target's era from its file (`parent_machine`), never from the date suffix. Check
`ls data/01_raw/cards/` before assuming a target is absent. Note `t_active_end` when choosing a
window: a family-(1) kind needs genuine co-liveness (guide §8.1; Live patches).

## How to run it

Follow `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md` — the Tier-1 worktree-supervisor
template (§"If MODE=AUTHOR" and the "Dispatch prompt") and its **Live patches** block (updated
2026-09-10 for the `StateVariableUnit` enum + `note`, the `machine_lifespan` floor of 1, the
`structural_homology` / `signal_arbitrage` kinds, the pin gate, the DISTINCT FROM banner and the
`gate_cards.py --targets` pre-flight) — with these adjustments:

- You ARE the Tier-1 supervisor, in a worktree the orchestrator created. Dispatch Tier-2 Sonnet
  authors via the Agent tool, `model: sonnet`, **at most 2 concurrently**, NO worktree isolation
  (they write into your worktree; give them its absolute path). Order: mafia + yakuza, then triads,
  then bratva last.
- Every Sonnet dispatch gets the guide verbatim, the Live patches verbatim, the sibling list above,
  the session-sibling ids (so banners can name them), and the pin instructions: fetch every citation
  with `scripts/snapshot_sources.py` and write `url`/`oldid`/`retrieved`/`snapshot_sha256`
  (+ `quoted_span` on `[CANON]` person/date/statistic claims). PDFs and Wayback captures are
  supported (B3). A source with no URL/DOI leaves the pin fields unset and says so in `notes`.
  Never invent an `oldid`, DOI or hash.
- `parasitic_extraction` is under review (R2 surfaced a definition/field conflict, see
  `phase-1-TODO-cards/outputs/v0.2-surfaces.md` §"Remediation R2"): use it ONLY where the newer
  machine extracts from the older one and `relation_direction` says so; any older-extracts-newer
  mechanism goes to DECLINED COUPLINGS prose and a STATUS note, not a coupling.
- Pre-flight: `uv run python scripts/gate_cards.py --targets <ids>` before authoring. Run the full
  lightweight gate from the template (round-trip, cross-card validators, Tensions grep,
  **PROVENANCE PIN GATE** via `snapshot_sources.py --verify`, `bootstrap_aliases.py`,
  `tests/pipelines/test_ingest_e2e.py`), then `uv run python scripts/gate_cards.py <ids>` and
  `uvx pre-commit run --files data/01_raw/cards/<id>.yaml ...`. Full suite with credentials
  blanked (`CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY=""`,
  timeout ≥ 400 s) before the final commit; baseline 1850 passed / 3 skipped / 1 xfailed.
- Commit per card on your branch: the card, `conf/base/aliases/`,
  `data/02_intermediate/source_snapshots/`, then STATUS/PROGRESS rows in the close-out commit.
  **Do not push, do not merge.** No sentinel file — the Agent tool notifies.
- Maintain `AGENT_STATE.md` per `docs/briefs/2026-09-08/COMMON.md` §3; delete it in the final
  commit. Scratch under your scratchpad `3x/`.

## Report back

Branch + tip; per card: pinned / unpinned-with-reason citation counts, couplings authored vs
declined (with kinds), banners; gate + suite lines; any schema gap or prompt defect (v0.2-surfaces
style, logged in the surfaces file); anything you refused and why.

## Hard constraints

Never modify `schema.py`, `card-authoring-guide.md`, `meta-supervisor-prompt.md`, `brief.md`,
any `findings.md`, any script, or any existing card (a `DISTINCT FROM` banner lives in the NEW
card only). Never `uv add`. This brief, the prompts and any agent message are **not citable
sources**.
