# Phase 1 — Status

**Created**: 2026-05-24 (skeleton); **rewritten** 2026-05-25 (post-Phase-0 + Phase −1 close).
**Phase brief**: `brief.md` (sibling — supervisor's operating manual).
**Closes when**: ≥200 validated cards on main in `data/cards/`, lineage + cross-era audits PASS, 10-card manual review PASS, `data/prime_radiant.duckdb` populated. Rename to `phase-1-DONE-cards/`.
**Blocked by**: nothing — Phase 0 + Phase −1 both closed 2026-05-25.

## Cumulative card count

- **Already in `data/cards/` from Phase 0 A.3** (6 cards): `venice-1500-maritime-trade.yaml`, `joint-stock-company-mercantile-1602.yaml`, `joint-stock-company-industrial-1850.yaml`, `joint-stock-company-platform-1980.yaml`, `wikipedia-2001.yaml`, `bioregional-rewilding-2020.yaml`.
- **Target**: ~360 (floor 200) per `MVP_PLAN.md` §3. Net new in Phase 1: ~354.

## Batched-dispatch checkboxes (per `brief.md` §4)

### Batch 1 — Pilot (30 cards, stress-test composition)

- [ ] Batch 1 plan written (`outputs/batch-1-plan.md`: card IDs + atlas/Wave-6 source + dispatch order)
- [ ] 6 lineage-chain cards dispatched + landed (CentralBank Wisselbank-1609 + BoE-Gold-1844; Military Standing-Louis-XIV-1660 + Conscript-Levée-1793; InfoSubstrate Print-Gutenberg-1450 + NewspaperBroadcast-1830)
- [ ] 8 MM atlas-stub cards dispatched + landed (cluster-mix: MM-01/04/09/10/12/14/27/31)
- [ ] 8 DM atlas-stub cards dispatched + landed (cluster-mix: DM-01/04/09/11/24/30/31/36)
- [ ] 5 LM Wave-6 stub cards dispatched + landed (open-source-ecosystem; decentralized-identity-protocol; llm-inference-platform; rewilding-project-network; mutual-aid-network-at-scale — note: rewilding-network already represented at 2020 instance; this is the class card)
- [ ] 3 Place/Path/Throughput-heavy cards dispatched + landed
- [ ] **Batch 1 gate** (5-point):
    - [ ] 30/30 Pydantic round-trip
    - [ ] cross-card validators PASS on cumulative `data/cards/`
    - [ ] 5-card manual spot-check PASS
    - [ ] 3-card Opus judge spot-check PASS (≥6/7 dims; zero HF)
    - [ ] No systematic gap surfaced ≥2 times (or: escalated + resolved)
- [ ] PROGRESS.md `batch-1 complete` row appended

### Batch 2 — Bulk middle (~120 cards)

- [ ] Batch 2 plan written (`outputs/batch-2-plan.md`)
- [ ] Remaining MM atlas stubs dispatched + landed (~32 cards)
- [ ] Remaining DM atlas stubs dispatched + landed (~32 cards)
- [ ] 6 more lineage-chain cards landed (complete the 5 canonical chains)
- [ ] ~50 hand-curated MM-Day / MM-Dawn cards landed
- [ ] **Batch 2 gate** (5-point; scaled to 120 cards: 10-card manual spot-check, 5-card Opus judge spot-check)
- [ ] PROGRESS.md `batch-2 complete` row appended

### Batch 3 — Final fill (~210 cards)

- [ ] Batch 3 plan written (`outputs/batch-3-plan.md`)
- [ ] Hand-curated MM-Dawn cards (~60)
- [ ] LM-Dawn cards beyond Wave-6 stubs (~40, all `[EXTRAP]`)
- [ ] Instance cards from `seeds/instances.txt` (~20)
- [ ] Place cards for canonical instances (Amsterdam, Antwerp, London, NYC, digital-network — Massey-style)
- [ ] **Batch 3 gate** (5-point + whole-corpus audits below)

### Phase-1-close whole-corpus audits

- [ ] Lineage-link audit PASS (no dangling `successor_of`/`preceded_by`; `identity_lineage_id` clusters connected)
- [ ] Cross-era coupling audit PASS (every LM card ≥3 `cross_era_couplings`; every coupling `target_id` exists)
- [ ] 10-card random manual review PASS (no rejections)
- [ ] All cards loaded into `data/prime_radiant.duckdb` (raw load; embeddings come in Phase 2)
- [ ] Consolidated user handoff report produced (per `brief.md` §9)
- [ ] Phase 1 close: PROGRESS row appended + directory renamed `phase-1-DONE-cards/`

## v0.2 surfaces log

Aggregate v0.2 candidates surfaced during Phase 1 here. Empty initially. Per `brief.md` §7: a single-card edge case is not a v0.2 trigger; ≥3-card pattern in a single batch escalates to user for schema-bump approval.

| Date | Surfacing card(s) | Description | Action (workaround / escalate / defer) |
|---|---|---|---|

## Notes

(Append observations, blockers, decisions here as they arise. Per `brief.md` §9, user check-ins reserved for: schema-bump escalation, Batch 1 gate FAIL, Phase-1-close.)
