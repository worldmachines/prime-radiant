# Phase 1 — Batch 1 plan (pilot, 30 cards)

**Author**: Phase 1 supervisor (2026-05-25)
**Spec**: `phase-1-TODO-cards/brief.md` §4 (Batch 1 composition + gate)
**Position**: ENTERED 2026-05-25; Phase 0 + Phase −1 both closed; 6 worked-example cards already in `data/cards/`.
**Cumulative target after Batch 1**: 36/360 cards on main.

---

## 1. Composition (30 cards, deliberately stressing the patterns Phase 0 A.3 surfaced)

| # | Card id (filename) | Source | Bucket |
|---|---|---|---|
| **Lineage chains (6 cards across 3 chains)** ||||
| L1 | `machine:central-bank-wisselbank-merchant-1609` | Wave-6 substitution-lineage §Chain-3 (anchor) | CentralBank chain |
| L2 | `machine:central-bank-boe-gold-1844` | Wave-6 substitution-lineage §Chain-3 (successor; successor_of → L1) | CentralBank chain |
| L3 | `machine:military-standing-louis-xiv-1660` | Wave-6 substitution-lineage §Chain-4 (anchor — Mercantile-1300 predecessor deferred to Batch 2) | Military chain |
| L4 | `machine:military-conscript-levee-1793` | Wave-6 substitution-lineage §Chain-4 (successor; successor_of → L3) | Military chain |
| L5 | `machine:info-substrate-print-gutenberg-1450` | Wave-6 substitution-lineage §Chain-5 (anchor — Scribal predecessor deferred to Batch 2) | InfoSubstrate chain |
| L6 | `machine:info-substrate-newspaper-broadcast-1830` | Wave-6 substitution-lineage §Chain-5 (successor; successor_of → L5) | InfoSubstrate chain |
| **MM atlas stubs (8 cards across clusters A/B/C/D/F/G)** ||||
| M1 | `machine:british-empire-state-machine-1815` | atlas MM-01 | Cluster A |
| M2 | `machine:german-imperial-nation-state-1871` | atlas MM-04 | Cluster B |
| M3 | `machine:standard-oil-1870` | atlas MM-09 | Cluster C |
| M4 | `machine:ford-motor-system-1908` | atlas MM-10 | Cluster C |
| M5 | `machine:bell-system-att-1876` | atlas MM-12 | Cluster C |
| M6 | `machine:us-new-deal-admin-state-1933` | atlas MM-14 | Cluster D |
| M7 | `machine:national-electrical-grid-insull-1882` | atlas MM-27 | Cluster F |
| M8 | `machine:post-humboldtian-research-university-1810` | atlas MM-31 | Cluster G |
| **DM atlas stubs (8 cards across clusters H/I/J)** ||||
| D1 | `machine:amazon-commerce-platform-1994` | atlas DM-01 | Cluster H (platforms) |
| D2 | `machine:meta-social-media-platform-2004` | atlas DM-04 | Cluster H |
| D3 | `machine:uber-rideshare-gig-platform-2009` | atlas DM-09 | Cluster H |
| D4 | `machine:aws-cloud-infrastructure-2006` | atlas DM-11 | Cluster I (cloud/finance) |
| D5 | `machine:github-code-collaboration-2008` | atlas DM-25 (**substitution for DM-24 Wikipedia** which is already on disk as `wikipedia-2001.yaml`; DM-25 keeps the cluster J Knowledge/Governance representation) | Cluster J |
| D6 | `machine:linux-open-source-ecosystem-1991` | atlas DM-30 | Cluster J |
| D7 | `machine:icann-ietf-w3c-internet-governance-1998` | atlas DM-31 | Cluster J |
| D8 | `machine:openai-foundation-model-lab-2015` | atlas DM-36 | Cluster J |
| **LM Wave-6 class stubs (5 cards; all `motor=null`; all `[EXTRAP]` body)** ||||
| LM1 | `machine:open-source-ecosystem-class` | Wave-6 cross-era-coupling-typology §5 Stub 1 | LM class |
| LM2 | `machine:decentralized-identity-protocol-class` | Wave-6 cross-era-coupling-typology §5 Stub 2 | LM class |
| LM3 | `machine:llm-inference-platform-class` | Wave-6 cross-era-coupling-typology §5 Stub 3 | LM class |
| LM4 | `machine:rewilding-project-network-class` | Wave-6 cross-era-coupling-typology §5 Stub 4. Distinct from existing instance card `bioregional-rewilding-2020.yaml` — this is the **class** card. | LM class |
| LM5 | `machine:mutual-aid-network-scale-class` | Wave-6 cross-era-coupling-typology §5 Stub 5 | LM class |
| **Place / Path / Throughput-heavy (3 cards)** ||||
| P1 | `place:amsterdam-1650` | Sassen/Massey/Braudel global-city analog to Venice exemplar; anchors L1 (Wisselbank) | Place |
| P2 | `path:silk-spice-route-eastward-1500` | Bryant Path entity; already referenced as `flows_in` on `venice-1500-maritime-trade.yaml` so the dangling link closes | Path |
| P3 | `machine:container-shipping-sealand-1956` | atlas MM-22 (heavy-Throughput MM with TEU/yr flow numbers + bunker-fuel EROI; spans MM→DM) | Heavy-Throughput MM |

**Total**: 6 + 8 + 8 + 5 + 3 = 30.

**Substitution note (DM-25 for DM-24)**: STATUS.md called out DM-24 Wikipedia, but `wikipedia-2001.yaml` is already on disk as a Phase 0 A.3 worked-example card. Re-authoring would duplicate. DM-25 GitHub is in the same cluster (Cluster J — DM Knowledge/Governance) and shares the load-bearing attributes (light, push, emergent network effects, OSS substrate). No deviation from the Batch 1 stress-test intent.

---

## 2. Stress-test coverage (per brief §4)

The composition deliberately exercises every load-bearing pattern Phase 0 A.3 surfaced:

| Pattern | Cards exercising it |
|---|---|
| `successor_of` + `identity_lineage_id` + `succession_type` + `typology_break_pattern` + `lineage_substrate` (§12.1.11) | L2, L4, L6 |
| `motor`, `heavy_or_light`, `wallerstein_position_*`, `tep_paradigm_*`, `organizational_history` | M1–M8 (MM atlas, full body) |
| `cross_era_couplings` density + `class_card`/`notable_instances` discrimination + `dm_current` (oq-6-3) | D1–D8 (DM atlas; DM=≥1 cross-era to MM per HF/§12.2.1) |
| LM `motor=null` (§12.1.2) + `confidence<0.5 ⇒ [EXTRAP]` (§12.1.7) + ≥3 `cross_era_couplings` (§12.2.2) + `capture_resistance_index` / `rewilding_fraction` / `liveness_temporal_coupling` (Wave-0 LM variables) + `lineage_substrate ∈ {technical_memory, hybrid}` (oq-6-14) + `proletarianization_risk` | LM1–LM5 (each pure-LM gauntlet) |
| Place-extra (§12.1.9 — `flows_in`/`flows_out` required, `local_time_rate`, `place_subtype`, Sassen/Massey block) | P1 |
| Path-extra (§12.1.10 — `source_id`/`target_id`/`path_type` required, `path_mediation_kind`, `bidirectional`) | P2 |
| Heavy-Throughput with `flow_type=energy` EROI numbers + Smil Commodity enum | P3 |
| `class_agency_delta` as per-snapshot dict (Wave 9 §3.1.5 fix) | every multi-snapshot card |
| `tep_paradigm_contested=true` (multi-paradigm spanning) | M2 (tep3→tep4), M8 (tep2→tep3), P3 (tep4→tep5) |
| `wallerstein_position_geographic ≠ wallerstein_position_functional` | D4 (AWS core/core), D3 Uber, D7 ICANN-IETF-W3C (multi-body), and a TSMC-style split for any periphery_irruption card |
| Latour `mode_set` multi-mode | M6 New Deal `[POL, LAW, ORG]`, M8 University `[ORG, ATT, REL]`, D8 OpenAI `[TEC, ORG, ATT]` |
| `dm_current` on DM-Day cards (oq-6-3 patch — most DM in this batch carry `late_modernity`/`metamodernity` flags) | D1–D8 |
| `succession_type=substitution` (chain anchor → successor with input/output replacement) | L2, L4, L6 |
| P29 anti-pitfall (SuccessionType vs CrossEraCouplingKind confusion) | every card carrying both `succession_type` and `cross_era_couplings[].kind` is a P29 stress case |

This is the maximum-information batch composition for surfacing v0.2 candidates: if the 22 atlas-driven absorbances (SYNTHESIS v2 §2.3) + the 2 Phase-0 round-trip surfaces (S2/S3) + Wave-7 substrate_jump patch (§10.2 (i)) cover the actual authoring stress field, this batch will produce a 5-point gate PASS. If a 23rd absorbance is real, it will surface here at low blast radius.

---

## 3. Dispatch order (parallel groups of ≤6)

Lineage chains require predecessor → successor sequencing. Other cards parallel-batched.

### Group A (parallel ≤6) — lineage anchors + 3 MM stubs
- L1 `central-bank-wisselbank-merchant-1609` (chain anchor)
- L3 `military-standing-louis-xiv-1660` (chain anchor)
- L5 `info-substrate-print-gutenberg-1450` (chain anchor)
- M1 `british-empire-state-machine-1815`
- M2 `german-imperial-nation-state-1871`
- M3 `standard-oil-1870`

### Group B (parallel ≤6; BLOCKED on Group A landing) — lineage successors + 3 MM stubs
- L2 `central-bank-boe-gold-1844` (successor_of: [L1])
- L4 `military-conscript-levee-1793` (successor_of: [L3])
- L6 `info-substrate-newspaper-broadcast-1830` (successor_of: [L5])
- M4 `ford-motor-system-1908`
- M5 `bell-system-att-1876`
- M6 `us-new-deal-admin-state-1933`

### Group C (parallel ≤6) — remaining MM + DM platforms
- M7 `national-electrical-grid-insull-1882`
- M8 `post-humboldtian-research-university-1810`
- D1 `amazon-commerce-platform-1994`
- D2 `meta-social-media-platform-2004`
- D3 `uber-rideshare-gig-platform-2009`
- D4 `aws-cloud-infrastructure-2006`

### Group D (parallel ≤6) — DM Knowledge/Governance + Place + Path
- D5 `github-code-collaboration-2008`
- D6 `linux-open-source-ecosystem-1991`
- D7 `icann-ietf-w3c-internet-governance-1998`
- D8 `openai-foundation-model-lab-2015`
- P1 `amsterdam-1650` (Place)
- P2 `silk-spice-route-eastward-1500` (Path)

### Group E (parallel ≤6) — LM stubs + heavy-Throughput MM
- P3 `container-shipping-sealand-1956` (heavy-Throughput MM)
- LM1 `open-source-ecosystem-class`
- LM2 `decentralized-identity-protocol-class`
- LM3 `llm-inference-platform-class`
- LM4 `rewilding-project-network-class`
- LM5 `mutual-aid-network-scale-class`

**Wall-clock estimate**: ~5 sequential waves × ~6-10 min/wave ≈ 30-60 min total. Each sub-subagent runs ~600-900 lines of YAML output.

---

## 4. Per-sub-subagent prompt shape

Every dispatch passes:

1. **Identity**: card id (`id:` value to use), filename to write to (`data/cards/<basename>.yaml`), one-line description, atlas/Wave-6 source citation.
2. **System prompt reference**: read `phase-1-TODO-cards/prompts/card-authoring-guide.md` verbatim and apply.
3. **Schema law**: read `prime_radiant/schema.py` (or `phase-0-DONE-schema/outputs/schema_v0.1.md`) for any field whose semantics are unclear; never invent enum values.
4. **Exemplar**: read **one** of the six Phase-0 cards in `data/cards/` closest in structural shape (Place → `venice-1500-maritime-trade.yaml`; lineage-chain anchor → `joint-stock-company-mercantile-1602.yaml`; lineage-chain middle/end → `joint-stock-company-industrial-1850.yaml` / `-platform-1980.yaml`; classes-first instance / DM-Day flywheel → `wikipedia-2001.yaml`; LM `motor=null` gauntlet → `bioregional-rewilding-2020.yaml`). **Imitate exemplar structure exactly** (YAML field order, comment style, multiline `>-` description, source citation form). The exemplars round-trip cleanly through Pydantic v0.1 — copy their conventions to inherit that guarantee.
5. **Hard constraints (per brief §3.1, §4, §8)**:
   - Schema §12.1 hard invariants verbatim (P29 anti-pitfall = NEVER use a `SuccessionType` value as a `CrossEraCouplingKind` or vice versa).
   - LM cards MUST set `motor: null` (§12.1.2).
   - LM cards SHOULD have ≥3 `cross_era_couplings` targeting MM/DM cards (§12.2.2 — Phase-1-close hard).
   - DM cards SHOULD have ≥1 `cross_era_couplings` targeting MM (§12.2.1).
   - `confidence < 0.5` ⇒ `canon_flag` includes `EXTRAP` (§12.1.7) — applies per LM card AND per CrossEraCoupling.
   - `gravitational_type` NEVER set (derived).
   - `is_place` XOR `is_path` (mutually exclusive).
   - Place cards: `flows_in` AND `flows_out` non-empty, `local_time_rate ∈ [0.1, 10.0]`, `place_subtype` set.
   - Path cards: `source_id`, `target_id`, `path_type` required.
   - `successor_of` non-empty ⇒ ALL FIVE of `identity_lineage_id`, `succession_type`, `typology_break_pattern`, `succession_date_range`, `lineage_substrate` required.
   - State-variable `name` MUST be in the 51-name canonical registry (§10) OR pass through the closed alias map.
   - Schema-extension proposals (e.g., a state-variable name not in the registry, a commodity not in the Smil enum) go to the supervisor as a noted gap — never invent.
6. **Round-trip**: before declaring done, run
   ```
   uv run python -c "import yaml; from prime_radiant.schema import Machine; m = Machine(**yaml.safe_load(open('data/cards/<basename>.yaml'))); print(m.id)"
   ```
   from the project root. If it errors, fix the card and re-run. If it errors and the fix isn't obvious, surface the error to the supervisor as a v0.2 candidate.
7. **Deliverable**: the YAML file at the absolute output path + a ≤200-word reply with: (a) any schema gap surfaced, (b) any `[STUB]` / `[EXTRAP]` patches that beat a hallucinated value, (c) one-line confirmation that Pydantic round-trip PASSED.
8. **Word/line budget**: 650–900 lines of YAML matches the Phase 0 exemplar range.

For lineage successors in Group B, the prompt also passes:
- the predecessor's `identity_lineage_id` value (so the successor shares it),
- the predecessor's `id` (so `successor_of: [<predecessor-id>]` is set),
- the chain's `succession_type` from Wave-6 substitution-lineage (`substitution` in all 3 chains for Batch 1).

---

## 5. Per-card seed material (compact reference for the sub-subagent prompts)

Each prompt embeds the relevant compact seed from the atlas / Wave-6 brief so the sub-subagent doesn't need to re-read the entire 80-stub atlas. The seeds are the stub-block lines from `research/09-atlas/dm-mm-industrial-stubs/findings.md` (or the Wave-6 LM stub or lineage-chain block).

(Inline expansion deferred to per-Agent-dispatch prompts; the source blocks live at the cited line ranges in the corresponding findings.md.)

---

## 6. Quarantine handling

Per brief §5.4, cards failing Pydantic round-trip irrecoverably go to `phase-1-TODO-cards/outputs/quarantine/<id>.yaml` with a 1-line failure note in `outputs/quarantine-log.md`. Cards needing a re-prompt (sub-subagent error, not a schema gap) get re-dispatched with the specific error included in the new prompt.

---

## 7. Closing check (Batch 1 gate)

Per brief §4 (Batch 1 gate). The 5-point gate runs after all 30 cards land:

1. **30/30 Pydantic round-trip** — `uv run python` per card.
2. **Cross-card validators PASS** — `uv run pytest` on cumulative `data/cards/` (6 phase-0 + 30 batch-1 = 36 cards).
3. **5-card manual spot-check** — supervisor reads 5 random cards for slop, hallucinated couplings, `[STUB]`/`[EXTRAP]` honesty, inline source citations.
4. **3-card Opus judge spot-check** — 1 MM + 1 DM + 1 LM card scored against `phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md`. Each must score ≥6/7 dims PASS, zero HF.
5. **No systematic gap surfaced ≥2 times** — single-card edge cases are sub-subagent errors (re-prompt); ≥2 = real v0.2 candidate (escalate per brief §7).

On PASS: commit cumulative `data/cards/` to main, append PROGRESS.md `batch-1 complete` row, check off STATUS.md boxes, proceed to Batch 2 planning. On FAIL: pause, triage, escalate to user per brief §9 reserved check-ins.
