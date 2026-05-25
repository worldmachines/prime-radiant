# Notes — research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md

## Source

- `research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md`
- Sub-source notes: `notes/geels-2002-paper.md`, `notes/geels-schot-2007-paper.md`, `notes/geels-2019-review.md`, `notes/smith-voss-grin-2010.md`, `notes/horse-car-data.md`
- Wave 4; HIGH canon confidence for MLP typology.

## Entities the schema must represent

- **Machine** with three-level stratification (MLP):
  - **Niche** (micro): protected incubation room; high variation, low stability; "hopeful monstrosities."
  - **Regime** (meso): semi-coherent rule-set across 7 dimensions (technology, user practices/markets, symbolic meaning, infrastructure, industry structure, policy, techno-scientific knowledge); incremental innovation only.
  - **Landscape** (macro): deep structural trends; exogenous context; harder to change than regimes.
- **Transition event** — graph edit that changes `world_machine_phase` or `geels_level` on a Machine; carries `transition_pathway` label.
- **Landscape pressure** (typed sub-class) — exogenous structural pressure bearing on regime-level machines; has intensity, pace_layer, polity_scope.
- **Niche-inside-regime** Machines (historical DM-niche inside MM examples: Lunar Society of Birmingham, vernacular print culture, Spinoza/Bayle/Hume heretical circles).

## Relations the schema must encode

- **Niche → Regime** transitions (the four pathways below).
- **Multiple niche → regime symbiotic links** over successive time-steps (signature of Reconfiguration pathway): `add_path` edges with `relation_type=symbiotic`.
- **Landscape pressure → regime destabilization** — pressure creates "windows of opportunity."
- **Pathway sequencing** allowed: a system may begin Transformation, shift to Reconfiguration, tip to Substitution (Geels 2019).
- **Perez × Geels coupling** (table mapping TEP phase → default Geels pathway, with conditions for alternatives).
- **Regime 7-dimensional alignment**: regime stability comes from linkages across all seven dimensions simultaneously.

## Attributes / state variables

- `geels_level: enum {niche, regime, landscape}` — on Bryant Machine; `wave_source = "wave4_geels"`. Fills Wave 1 stub.
- `transition_pathway: enum {transformation, reconfiguration, technological_substitution, de_alignment_re_alignment}` — VERBATIM ENUM — on any edit event that changes `world_machine_phase` or `geels_level`.
- `world_machine_phase: enum {dawn, day, dusk}` — co-used with `geels_level` (e.g., hyperscaler-ai-infra: niche→regime, `world_machine_phase=dawn`).
- **Landscape pressure sub-class** (typed dataclass, all required):
  - `name: str` (e.g., `"climate_change"`)
  - `target_regimes: list[Machine.id]`
  - `intensity: float [0.0, 1.0]`
  - `pace_layer: PaceLayer` enum (`nature | culture | governance | infrastructure | commerce | fashion`)
  - `polity_scope: enum {local, national, continental, civilizational, planetary}`
- Detection state variables tied to pathway diagnosis (referenced from Wave 0):
  - `fiat_progress_credibility: float`
  - `narrative_coherence: float`
  - `heretic_density: float`
  - `zombie_persistence_index: float`
  - `capture_resistance_index: float`
  - `mm_byproduct_load: enum {low, moderate, high, critical}`
  - `push_fragmentation_count: int`
  - `tep_phase: enum`
  - `triple_alignment_flag: bool`
  - `gravitational_type: enum {dark, dim, satellite, bright, black_hole, rogue}`

## Vocabularies / enums

### `transition_pathway` enum (VERBATIM)

- `transformation` — incumbents adapt; regime survives substantially intact; no niche breaks through. Niche readiness LOW; landscape pressure MODERATE/gradual.
- `reconfiguration` — symbiotic niche innovations absorbed sequentially; cumulative architectural change without rupture. Niche readiness MEDIUM/symbiotic; landscape pressure SUSTAINED.
- `technological_substitution` — niche breaks through and replaces regime; clear winner. Niche readiness HIGH/mature/substitutive; landscape pressure STRONG, often discrete event.
- `de_alignment_re_alignment` — sudden strong shock collapses regime before niche ready; interregnum; multiple alternatives compete; eventual re-alignment. Niche readiness LOW at shock time; landscape pressure STRONG, sudden shock.

### `geels_level` enum

`niche | regime | landscape`

### `polity_scope` enum (for landscape pressures)

`local | national | continental | civilizational | planetary`

### Regime 7-dimensional alignment vector (constraint structure, not stored enum)

`technology, user_practices_markets, symbolic_meaning, infrastructure, industry_structure, policy, techno_scientific_knowledge`

## Constraints

- **Levels are analytical/heuristic, NOT ontological** (Geels 2002, p. 1260): schema should not treat levels as physical strata.
- **Pathway detection criteria are composite signals** — each pathway requires multiple Wave 0/1/2/3 state variables to fire together (e.g., De-alignment/re-alignment requires `narrative_coherence < 0.15` AND `fiat_progress_credibility < 0.15` AND `capture_resistance_index > 0.15` within 25-yr window).
- **Gramsci Gap = de-alignment/re-alignment at civilizational scale** — Wave 0 composite signal IS the de-alignment detection criterion.
- **Pathway sequencing allowed**: schema must support transitions changing pathway label mid-process (Transformation → Reconfiguration → Substitution).
- **Regime 7-dimensional check**: a regime change requires alignment shift across all seven dimensions, not just one.
- **All LM signals carry [EXTRAP]** per Wave 0 mandate. LM landscape lock-in requires three signals converging (AND logic), confirmed by `heretic_density > 0.20`.
- **`triple_alignment_flag` boost rule** (from Perez integration): `tep_phase=turning_point` AND `PSI > polity_peak × 0.60` boosts H cells to VH in MM-Dusk / DM-Day columns.

## Tensions / deferred decisions

- **Perez × Geels phase semantics conflict**: Perez phases are *paradigm-level diffusion* (irruption→frenzy→TP→synergy→maturity) while Geels pathways are *transition-mechanism types* (transformation/reconfiguration/substitution/de-alignment-re-alignment). Coupling table provides default mapping but with "Condition for alternative" branches — the schema needs BOTH fields, not a single combined enum.
- **Turning Point ambiguity**: Perez TP = de-alignment/re-alignment BY DEFAULT but = Technological substitution if niche is mature. The 2001–2025 TEP5 TP is classified as de-alignment/re-alignment at WM scale because DM not yet mature enough.
- **`geels_level` for civilizational/WM-scale machines**: nation-state sovereignty operates as landscape "at WM scale" but as a regime at sub-WM scale. Implies `geels_level` may need a `polity_scope` qualifier.
- **Hyperscaler AI infra straddles niche→regime**: how to encode a Machine in transit between levels (use `niche → regime` shorthand? Or both timestamped values?).
- **LM landscape lock-in is multi-signal** — single field is insufficient; needs composite trigger.

## Direct quotes worth preserving

- Niche: "Protected incubation rooms for radical novelties, shielded from mainstream market selection." (Geels 2002)
- Regime: "Semi-coherent set of rules carried by different social groups." (Geels 2002, citing Rip & Kemp / Nelson & Winter)
- Landscape: "Set of deep structural trends... external structure or context for interactions of actors." (Geels 2002)
- "Context is even harder to change than that of regimes." (Geels 2002)
- "Not ontological descriptions of reality, but analytical and heuristic concepts." (Geels 2002, p. 1260)
- Regime stability: "linkages between heterogeneous elements" across all seven dimensions simultaneously.
- Radical innovations are "hopeful monstrosities that require protection precisely because they cannot yet compete on regime metrics."
- Pathway typology axes (Geels & Schot 2007): **niche readiness × landscape pressure character**.
- Pathways can switch mid-process (Geels 2019): "A system may begin as Transformation (incumbents adapt), shift to Reconfiguration (niche adopted as add-on), then tip to Substitution when a mature niche arrives."
