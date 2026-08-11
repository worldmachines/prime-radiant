# AGENT_STATE — card session 3.v (§1.7.h biophysical / agronomic / material)

## Mission

Author ~20 Machine Cards for §1.7.h (crops, livestock, water, mining as civilizational machines)
into `data/01_raw/cards/`, taking the corpus 400 → ~420/500. Session cap ~20; STOP at the cap or
the cluster, whichever comes first. Do NOT start §1.7.i.

Branch: `worktree-agent-ab9ed7ac1d8b19f86` (worktree at
`/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-ab9ed7ac1d8b19f86`),
based on `main` @ `8ea14cb`.

## DONE

- Pre-flight disk grep: **none** of the 22 seed ids are on disk; no near-duplicate under a
  different id. Adjacent-but-distinct cards that new cards must differentiate from (recorded so a
  successor does not redo the grep): `three-field-crop-rotation-1000`,
  `manorial-system-carolingian-800`, `agroforestry-cooperative-class`, `seed-saving-network-class`,
  `water-stewardship-watershed-class`, `freshwater-sanitation-municipal-1840s`, `suez-canal-1869`,
  `panama-canal-1914`, `manchester-cotton-mill-complex-1780`, `east-india-company-1600` /
  `-instance-1709`, `potosi-silver-mountain-1545`, `aztec-mexica-tribute-1428`,
  `place:johannesburg-1886-2025`, `place:mexico-city-1500-2025`, `standard-oil-1870`,
  `us-steel-corporation-1901`, `national-park-1872`, `conservation-ngo-1960`,
  `bioregional-rewilding-2020`, `indian-colonial-railway-state-1853`.
- Reusable gate script written (round-trip, §8.1 both directions, empty-window scan, §12.1.6 both
  directions, cross-era kind/path_type, §B.3 DM/LM density, Tensions grammar, DISTINCT FROM
  banner, dangling-target soft scan, then `validate_card_collection` over the whole corpus).
  Path: `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/800a5fe2-1f2a-47a4-8d30-10640cd8b6e5/scratchpad/gate.py`
  Smoke-tested against 2 existing cards; behaves.
- Common dispatch brief written to
  `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/800a5fe2-1f2a-47a4-8d30-10640cd8b6e5/scratchpad/pr-3v-common.md`

## IN PROGRESS

**SB1 dispatched** (4 concurrent Sonnet sub-agents, one card each). Uncommitted paths expected:
`data/01_raw/cards/rice-paddy-east-asia-class.yaml`,
`data/01_raw/cards/maize-mesoamerica-class.yaml`,
`data/01_raw/cards/potato-andean-then-irish-class.yaml`,
`data/01_raw/cards/wheat-mediterranean-class.yaml`.
Waiting on each sub-agent's **completion notification** before gating — 3.u committed two
half-written cards by polling for file existence instead; do not repeat that.

## NEXT (sub-batches, in order; ≤4 Sonnet sub-agents each, one card each)

- SB1 crops A: `rice-paddy-east-asia-class`, `maize-mesoamerica-class`,
  `potato-andean-then-irish-class`, `wheat-mediterranean-class`
- SB2 crops B / plantation: `sugar-cane-caribbean-plantation-class`,
  `cotton-american-south-plantation-1793`, `opium-bengal-china-trade-class`,
  `coffee-ethiopian-then-brazilian-colombian-class`
- SB3 livestock + first water: `cattle-american-great-plains-class`,
  `tyson-broiler-chicken-system-1935`, `factory-fishing-fleet-class`,
  `mesopotamian-canal-irrigation-class`
- SB4 water: `aztec-chinampas-floating-gardens-class`, `persian-qanat-underground-class`,
  `tang-grand-canal-china-605`, `california-water-project-1960`
- SB5 mining: `witwatersrand-gold-mining-1886`, `congolese-cobalt-mining-class`,
  `australian-iron-ore-pilbara-class`, `chilean-copper-chuquicamata-class`
- ROLLS TO NEXT SESSION (cap): `enclosure-acts-uk-1604-1914`,
  `brazilian-amazon-cattle-frontier-class` (the §1.7.h land/forest pair).

Then: session close gate — full-collection validate, sanity greps, Opus judge spot-check on 3–5
new cards (≥6/7 dims, zero hard-fails), fix or flag, update `phase-1-TODO-cards/STATUS.md`, final
commit deletes this file.

## HOW TO RESUME

1. `git -C <worktree> log --oneline -5` to see which sub-batches landed.
2. `ls data/01_raw/cards/` and grep for the ids in NEXT — skip any already on disk and committed.
3. Re-read the two scratchpad files above (they are NOT in git; if the scratchpad is gone,
   re-derive from `phase-1-TODO-cards/STATUS.md` 3.u section + `card-authoring-guide.md`).
4. Gate command:
   `uv run python -W ignore <scratchpad>/gate.py <id-without-machine-prefix> ...`
5. `git checkout -- conf/base/aliases/` before EVERY commit. Never commit that directory.

## Factual traps flagged to authors (do not lose these)

- **`tang-grand-canal-china-605`**: 605 is **Sui** (Emperor Yang), not Tang. The Beijing–Hangzhou
  alignment is the **Yuan** (1280s) reconstruction. Keep the plan's id; get the prose right.
- **`california-water-project-1960`**: the State Water Project (Burns-Porter Act, 1960) is NOT the
  Owens Valley / Los Angeles Aqueduct (1913, city of LA) and NOT the federal Central Valley
  Project. The seed line conflates all three.
- **`witwatersrand-gold-mining-1886`**: Anglo American Corporation was founded **1917**, not 1886.
- **`cotton-american-south-plantation-1793`**: Whitney's gin — invented 1793, patented 1794.
