# AGENT_STATE — escalation #1: empty-window couplings

## 1. Mission

Corpus-wide repair of standing escalation #1. 343 couplings have a
`temporal_window[0]` that postdates an endpoint's `t_active_end`. Split:

- **Group A (143 edges)** — inheritance/succession/descent kinds. LEAVE THE
  DATA ALONE; deliverable is documentation in `src/prime_radiant/schema.py`.
- **Group B (200 edges, 138 cards)** — everything else. Delete the coupling;
  where the underlying relation is real, restate it as prose under a
  `DECLINED COUPLINGS` heading in the source card's `description`.

Branch base: `bc2b2d0` (tip of `worktree-agent-ab9ed7ac1d8b19f86`).

**Group A / Group B split rule (implemented in the scan script):** a kind is
Group A iff its lowercased name contains `inherit`, `descend`, `succeed`, or
`successor`. Group A kinds present: `adapted_inheritance` (121),
`hostile_inheritance` (16), `template_inheritance`, `weak_inheritance`,
`successor_to_in_spirit`, `succeeded_by`, `descends_from`,
`succeeds_in_practice`.

**DEFERRED — another agent owns these two files. DO NOT TOUCH:**

- `data/01_raw/cards/cotton-american-south-plantation-1793.yaml`
- `data/01_raw/cards/opium-bengal-china-trade-class.yaml`

**Also do not touch `conf/base/aliases/`** — `git checkout -- conf/base/aliases/`
before every commit if it changes.

## 2. DONE

**KEY FINDING — the justification for the Group B sweep.** The cross-era
typology in `research/01-ontology/cross-era-coupling-typology/findings.md`
explicitly requires a LIVE older machine for the three kinds that dominate
Group B; quote these in the notes:

- §1.5 `substrate_provision` — "Substrate_provision = older machine still
  FUNCTIONAL."
- §1.1 `zombie_dependency` — "the older machine can no longer reproduce its
  own conditions of existence" but PERSISTS (the SWIFT case). A machine that
  has ended is not a zombie, it is gone.
- §1.6 `sublimation_coupling` — the older machine "becomes obsolete", so it
  must be standing at the moment it is rendered irrelevant (mainframes vs.
  personal computing).
- The schema block also defines `temporal_window` as "calendar years active",
  and every canonical example in the findings uses a live-live window.

Also useful: a `place:` card's `t_active_end` is the end of the PERIOD THE
CARD MODELS, not the end of the city — say so in place-card notes.

- Group A documentation — `src/prime_radiant/schema.py`, block comment above
  `class Coupling` + docstrings on `Coupling` and `CrossEraCoupling` and an
  inline note on both `temporal_window` fields. Grep-findable via
  `temporal_window`. No validation logic changed.

- Group B commits so far (heaviest cards first):
  - `d4d612b` roman-republic-public-administration-509bce (7)
  - `c0c82b2` french-revolutionary-state, song-paper-money-jiaozi,
    caliphate-abbasid (12)
  - `83c656d` ig-farben, mali-empire-mansa-musa, mongol-yuan-pax-mongolica,
    qing-republican-modernization, london-1900, paris-1850-1930 (18)
  - alibaba, aws-cloud, bell-system-att, bismarckian-welfare, bretton-woods,
    byzantine-imperial, central-bank-boe-gold, central-bank-wisselbank,
    chinese-ai-labs, ecological-debt-coordination (20)  [`4254276`]
  - electronics-assembly, facebook-instance, gleaning-collective,
    holy-roman-empire, info-substrate-print-gutenberg, italian-city-state-
    banking-medici, london-stock-exchange, manchester-cotton-mill,
    medieval-guilds, meiji-japanese-state (20)  [`7936a18`]
  - mercado-libre, ottoman-tanzimat, owenite-cooperatives, papal-states,
    tokugawa-bakuhan, tokyo-stock-exchange, tsmc-advanced-semiconductor (14)
    [`375f838`]
  - transition-towns, underground-book-trade-france, underwood-tariff,
    university-medieval-bologna, wikihouse, zoom, antwerp, nairobi (16)
    [`dbfd666`]
  - aksum, amsterdam-bourse, argument-of-progress, asml, bank-of-amsterdam,
    bioregional-permaculture, bioregional-rewilding, blackrock-vanguard,
    brics, british-empire, buen-vivir, chatgpt (12)  [`6c62061`]
  - climate-cop, cloudflare, coinbase, community-land-trust, conservation-ngo,
    discord, east-india-company-1600, east-india-company-instance-1709,
    encyclopedie-diderot, extinction-rebellion, federal-reserve-qe, foxconn,
    gemini, general-motors-sloan (14)  [`e0dbfd9`]
  - german-imperial, github, gold-standard, google-deepmind, google-search,
    hanseatic-league, icann, indian-colonial-railway,
    info-substrate-newspaper-broadcast, info-substrate-scribal,
    inquisition-spanish, joint-stock-company-mercantile,
    linux-as-lm-heretic, linux-open-source, llm-inference-platform,
    low-tech-magazine (16)  [`65894d2`]
  - mamluk, manorial-system, massachusetts-bay, meta-social-media,
    microsoft-azure, military-mercantile, military-standing-louis-xiv,
    mongol-yam, national-gas-pipeline, new-nature-density,
    open-hardware-fab, open-source-ecosystem, openai-foundation-model,
    ottoman-millet, pluralism-substrate, reddit, reuters (17)
  - roman-catholic-church-tridentine, rothschild, sea-shopee, seed-saving,
    self-organized-criticality, slow-knowledge-school, smithsonian, snapchat,
    songhai, spotify-podcast, square-block, standard-oil, swift-network,
    tencent, three-field-crop-rotation, trans-siberian, uber, ubuntu (18)

Group B: 200 -> 16. Nearly done. From here cards are almost all single-edge; batch 14+. Group A steady at 143. `viol.py diff` clean.

## 3. IN PROGRESS

Nothing uncommitted.

## 4. NEXT

Group B card-by-card, heaviest first. Regenerate `groupb.json` with
`scan.py dump`, then `worklist.py <lo> <hi>` walks cards in descending
edge-count order. Write a spec file in the `apply.py` format and apply.

TOOLING GOTCHA (fixed, do not reintroduce): card files use BOTH zero-indent
and two-indent YAML list styles. `edit_card.py` must decide "did this list
become empty?" from the PARSED document (`d[fld] is None`), never from
indentation. An earlier indentation heuristic silently wrote `couplings: []`
over a still-populated list on a zero-indent card (meiji-japanese-state-1868)
and corrupted it. `audit.py <base>` is the guard: it diffs parsed coupling-id
sets per card against the base commit and must always report 0 problems.

All 29 cards whose cross-era list gets emptied are MM, so §12.2.1 (DM) and
§12.2.2 (LM) are not threatened; `viol.py diff` confirms after each chunk.

## 5. HOW TO RESUME

Scan / worklist scripts (scratchpad, regenerate if lost — the scan body is in
the task brief):

SCRATCHPAD IS SHARED WITH OTHER AGENTS — another agent clobbered `audit.py`
mid-run on 2026-08-27. This sweep's toolchain therefore lives in a PRIVATE
subdirectory `scratchpad/esc1/`; never write sweep scripts to the scratchpad
root. Toolchain: `scan.py` (counts + groupb.json), `worklist.py <lo> <hi>`
(per-card coupling blocks, descending edge count), `edit_card.py` (drop/note
primitives), `apply.py <spec>` (batch applier), `audit.py <base>` (safety
guard), `viol.py diff <base.json>` (DM/LM cardinality guard).

```
/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/27242c7d-2078-4ef5-b5fc-b26f397a5b42/scratchpad/esc1/scan.py    # counts + groupb.json
/private/tmp/claude-501/.../scratchpad/detail.py <card-id>...                 # full coupling dicts for a card
```

Verify after every chunk (must print PASS, count must not drop below 420):

```sh
uv run python -W ignore -c "
import glob, yaml, warnings; warnings.filterwarnings('ignore')
from prime_radiant.schema import Machine
from prime_radiant.validators import validate_card_collection
ms=[Machine(**yaml.safe_load(open(f))) for f in glob.glob('data/01_raw/cards/*.yaml')]
validate_card_collection(ms); print('PASS', len(ms))
"
```

Re-run the scan: Group A must stay at 143; Group B must fall monotonically
toward 0 (minus the two deferred cotton/opium cards).

House style for the `DECLINED COUPLINGS` prose: see
`data/01_raw/cards/chilean-copper-chuquicamata-class.yaml` and
`data/01_raw/cards/california-water-project-1960.yaml`.

Final step: `uv run pytest` from the repo root, then delete this file in the
final commit.
